#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lvl2spec.py
===========
Convert T2K level files (.lvl / .txt) into Advantest V93000 SmarTest 8 (SMT8)
level .spec files.

Mapping (taken from the reference conversion)
---------------------------------------------
  T2K level file                         SMT8 .spec
  -------------------------------------  ------------------------------------------
  # anything after '#'                   ignored (comment)
  Levels <name> { ... }                  spec <name> { ... }
  NonSequential { ... }                  only a wrapper - its pins are converted

  DIGITAL pin (has VIL / VIH / VOL / VOH)
  <pin> {                                setup digInOut <pin> {
      VIL = 0.0V;                            set level level1 {
      VIH = v33high;                             vih = v33high;
      VOL = v33high * 0.5;                       vil = 0 V;
      VOH = v33high * 0.5;                       vol = v33high * 0.5;
      VCL = ClampV * -1.0;                       voh = v33high * 0.5;
  }
                                                 //VCL = ClampV * -1.0;
                                             }
                                         }

  SUPPLY pin (has VForce)
  <pin> {                                setup dcVI <pin> {
      VSRange  = 8V;                         level.vrange = 8 V;
      IClampHi = 500mA;                      level.irange = 500 mA;
      VForce   = v33high;
      OPMode   = VSIM;                       action vforce Supplyaction {
  }                                              forceValue = v33high;
                                                 iclamp = 500 mA;
                                             }
                                             //OPMode = VSIM;
                                         }

  Names used in the converted lines      var Voltage v33high;  (var Current ... for IClampHi)
  Any other line (not understood)        copied into the spec with // in front
  Same parameter set twice in a pin      first one used, the others copied with //

Values: 0.0V -> 0 V, 500mA -> 500 mA, 8V -> 8 V; expressions such as
v33high * 0.5 are copied as they are.

Usage
-----
  1. Set OUTPUT_DIR below (a relative path is made next to this script).
  2. Run with ONE argument, either a single file or a folder:

     python3 lvl2spec.py /path/to/Levels_AnalogHighLev.lvl
         -> converts only that file

     python3 lvl2spec.py /path/to/lvl_folder
         -> converts every file in that folder ending with .lvl or .txt
            (sub-folders are not searched; files without a 'Levels' block
             are skipped with a warning)

  Each spec is saved as OUTPUT_DIR/<LevelsName>.spec, so the file name
  always equals the spec name inside it (checked after writing).

Exit codes: 0 = all files converted (read any WARNING lines),
            1 = a file could not be converted / bad argument

Works with Python 3.6 or newer, standard library only.
"""

import os
import re
import sys
from collections import OrderedDict

# ---------------------------------------------------------------------------
# Settings you may want to change
# ---------------------------------------------------------------------------
# Destination folder. Full path ("/home/akhil/specs"), "~/specs", or a
# relative path, which is made INSIDE THE FOLDER WHERE THIS SCRIPT IS SAVED.
OUTPUT_DIR = "./output"

# In folder mode, files ending with one of these are converted (not case sensitive)
INPUT_EXTS = (".lvl", ".txt")

# Text for the /** ... */ comment at the top. {src} = input file, {name} = spec name
HEADER_TEXT = "Converted from {src} (T2K Levels {name}) by lvl2spec.py"

# Name of the level set used by every digital pin:  set level level1 { ... }
LEVEL_SET_NAME = "level1"

# Name of the action used by every supply pin:  action vforce Supplyaction { ... }
SUPPLY_ACTION_NAME = "Supplyaction"

# Digital pins: T2K parameter -> SMT8 name inside "set level", written in this order
DIGITAL_MAP = OrderedDict([('VIH', 'vih'), ('VIL', 'vil'), ('VOL', 'vol'), ('VOH', 'voh')])

# Supply pins (dcVI)
SUPPLY_FORCE = 'VForce'      # -> action vforce <action> { forceValue = ...; }
SUPPLY_VRANGE = 'VSRange'    # -> level.vrange = ...;
SUPPLY_ICLAMP = 'IClampHi'   # -> level.irange = ...;  and  iclamp = ...;

# Unit of each converted parameter: used for numbers written without a unit
# (VIL = 0 -> 0 V) and for the type of variables used in it (var Voltage ...)
PARAM_UNIT = {'VIH': 'V', 'VIL': 'V', 'VOL': 'V', 'VOH': 'V',
              'VFORCE': 'V', 'VSRANGE': 'V', 'ICLAMPHI': 'A'}
VAR_TYPE_FOR_UNIT = {'V': 'Voltage', 'A': 'Current'}

# Blocks that only group pins (their pins are converted)
WRAPPER_BLOCKS = ('NonSequential', 'Sequential')

# Indentation
IND1 = ' ' * 4    # var / set / action / setup lines
IND2 = ' ' * 8    # set level / level.vrange / action lines
IND3 = ' ' * 12   # lines inside set level { } and action { }


# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------
class Log(object):
    def __init__(self):
        self.warnings = 0
        self.errors = 0

    def warn(self, src, line, msg):
        self.warnings += 1
        where = '%s:%d' % (src, line) if line else src
        sys.stdout.flush()
        sys.stderr.write('WARNING [%s] %s\n' % (where, msg))

    def error(self, src, msg):
        self.errors += 1
        sys.stdout.flush()
        sys.stderr.write('ERROR   [%s] %s\n' % (src, msg))


class ConvError(Exception):
    pass


# ---------------------------------------------------------------------------
# Step 1: read the file into a tree of { } blocks
# ---------------------------------------------------------------------------
class Block(object):
    def __init__(self, header, line):
        self.header = header
        self.line = line
        parts = header.split(None, 1)
        self.keyword = parts[0] if parts else ''
        self.name = parts[1].strip() if len(parts) > 1 else ''
        self.statements = []   # (text, line) - text without the ';'
        self.children = []

    def find_all(self, keyword):
        found = []
        for child in self.children:
            if child.keyword == keyword:
                found.append(child)
            found.extend(child.find_all(keyword))
        return found


def strip_comments(text):
    return re.sub(r'#[^\n]*', '', text)


def _add_statements(block, text, end_line):
    # end_line = line number at the end of `text`; work out each statement's line
    line = end_line - text.count('\n')
    for part in text.split(';'):
        stmt = re.sub(r'\s*\n\s*', ' ', part.strip())
        if stmt:
            first_char = len(part) - len(part.lstrip())
            block.statements.append((stmt, line + part[:first_char].count('\n')))
        line += part.count('\n')


def parse_blocks(text):
    text = strip_comments(text.replace('\r\n', '\n').replace('\r', '\n'))
    root = Block('', 1)
    stack = [root]
    pending = []
    line = 1
    for m in re.finditer(r'[{}]|[^{}]+', text):
        tok = m.group(0)
        if tok == '{':
            chunk = ''.join(pending)
            pending = []
            before, _, header = chunk.rpartition(';')
            _add_statements(stack[-1], before, line - header.count('\n'))
            blk = Block(' '.join(header.split()), line)
            stack[-1].children.append(blk)
            stack.append(blk)
        elif tok == '}':
            _add_statements(stack[-1], ''.join(pending), line)
            pending = []
            if len(stack) == 1:
                raise ConvError("line %d: '}' without a matching '{'" % line)
            stack.pop()
        else:
            pending.append(tok)
            line += tok.count('\n')
    if len(stack) > 1:
        raise ConvError("missing '}' for block '%s' opened at line %d"
                        % (stack[-1].header, stack[-1].line))
    _add_statements(root, ''.join(pending), line)
    return root


# ---------------------------------------------------------------------------
# Step 2: values
# ---------------------------------------------------------------------------
_NUM = r'(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
# number + unit: 0.0V, 500mA, 8 V, -1.2mV, 10uA
UNIT_RE = re.compile(r'(?<![\w.])(' + _NUM + r')\s*([pnumkM]?)([VA])(?!\w)')
PLAIN_NUM_RE = re.compile(r'^[-+]?' + _NUM + r'$')
IDENT_RE = re.compile(r'(?<![\w.])[A-Za-z_]\w*')
ASSIGN_RE = re.compile(r'^([A-Za-z_]\w*)\s*=\s*(.+)$')
SMT8_NAME_RE = re.compile(r'^[A-Za-z_]\w*$')
SPEC_LINE_RE = re.compile(r'^\s*spec\s+([A-Za-z_]\w*)\s*\{', re.MULTILINE)


def tidy_number(num):
    """'0.0' -> '0', '0.50' -> '0.5', '.5' -> '0.5' (exponent forms kept)."""
    if 'e' in num.lower():
        return num
    if '.' in num:
        num = num.rstrip('0').rstrip('.')
    if num.startswith('.'):
        num = '0' + num
    return num or '0'


def convert_value(expr, unit):
    """Returns (smt8_text, variable_names, had_bare_number)."""
    expr = ' '.join(expr.split())
    if PLAIN_NUM_RE.match(expr):
        sign = '-' if expr.startswith('-') else ''
        return '%s%s %s' % (sign, tidy_number(expr.lstrip('+-')), unit), [], True
    text = UNIT_RE.sub(lambda m: '%s %s%s' % (tidy_number(m.group(1)), m.group(2), m.group(3)),
                       expr)
    names = IDENT_RE.findall(UNIT_RE.sub(' ', expr))
    return text, names, False


_PREFIX = {'': 1.0, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'm': 1e-3, 'k': 1e3, 'M': 1e6}
_NUM_UNIT_ONLY_RE = re.compile(r'^([-+]?' + _NUM + r') ([pnumkM]?)[VA]$')


def same_value(a, b, unit):
    """True if two T2K values are the same: '500mA' == '0.5' (A) == '500 mA'."""
    ta, _, _ = convert_value(a, unit)
    tb, _, _ = convert_value(b, unit)
    ma, mb = _NUM_UNIT_ONLY_RE.match(ta), _NUM_UNIT_ONLY_RE.match(tb)
    if ma and mb:
        va = float(ma.group(1)) * _PREFIX[ma.group(2)]
        vb = float(mb.group(1)) * _PREFIX[mb.group(2)]
        return abs(va - vb) <= 1e-12 * max(abs(va), abs(vb), 1e-30)
    return ta.replace(' ', '') == tb.replace(' ', '')


def safe_spec_name(name):
    if SMT8_NAME_RE.match(name):
        return name
    name = re.sub(r'\W', '_', name)
    if not name or name[0].isdigit():
        name = '_' + name
    return name


# ---------------------------------------------------------------------------
# Step 3: build the spec model
# ---------------------------------------------------------------------------
class Pin(object):
    def __init__(self, name, kind):
        self.name = name
        self.kind = kind            # 'digital', 'supply' or None (not converted)
        self.levels = []            # digital: [('vih', 'v33high'), ...]
        self.vrange = None          # supply
        self.irange = None
        self.force = None
        self.iclamp = None
        self.comments = []          # lines copied with //


class Spec(object):
    def __init__(self, name):
        self.name = name
        self.vars = OrderedDict()   # name -> type
        self.pins = []
        self.comments = []          # spec-level lines copied with //

    def has_kind(self, kind):
        return any(p.kind == kind for p in self.pins)

    def has_action(self):
        return any(p.kind == 'supply' and p.force is not None for p in self.pins)


class Converter(object):
    def __init__(self, src, log):
        self.src = src
        self.log = log

    def warn(self, line, msg):
        self.log.warn(self.src, line, msg)

    def convert(self, text):
        root = parse_blocks(text)
        levels = root.find_all('Levels')
        if not levels:
            raise ConvError("no 'Levels <name> { ... }' block found")
        return [self.convert_levels(b) for b in levels]

    # -- one Levels block -> one spec ---------------------------------------
    def convert_levels(self, lblk):
        if not lblk.name:
            raise ConvError("line %d: 'Levels' block has no name" % lblk.line)
        spec = Spec(safe_spec_name(lblk.name))
        if spec.name != lblk.name:
            self.warn(lblk.line, "levels name '%s' is not a valid SMT8 name - spec and file "
                      "renamed to '%s'" % (lblk.name, spec.name))
        self.walk(lblk, spec)
        if not spec.pins:
            self.warn(lblk.line, "levels '%s' has no pins" % spec.name)
        return spec

    def walk(self, blk, spec):
        """Statements of Levels / NonSequential / Sequential are copied with //;
        child blocks are wrappers (walked into) or pins."""
        for text, _ in blk.statements:
            spec.comments.append(text)
        for child in blk.children:
            if child.keyword in WRAPPER_BLOCKS:
                if child.keyword == 'Sequential':
                    self.warn(child.line, "'Sequential' block: pins are converted, but the "
                              "power-up order and delays are not (check by hand)")
                self.walk(child, spec)
            else:
                spec.pins.append(self.convert_pin(child, spec))

    # -- one pin / pin group block ------------------------------------------
    def convert_pin(self, pblk, spec):
        name = pblk.header
        if not SMT8_NAME_RE.match(name):
            self.warn(pblk.line, "pin block name '%s' is not a single pin/group name" % name)
        for sub in pblk.children:
            self.warn(sub.line, "pin '%s': unexpected block '%s { }' inside - ignored"
                      % (name, sub.header))

        # read assignments; a parameter set twice -> first one used, rest commented
        first = OrderedDict()      # 'VIL' -> (index, value, line)
        rows = []                  # (text, KEY or None, value, line)
        for idx, (text, line) in enumerate(pblk.statements):
            m = ASSIGN_RE.match(text)
            if not m:
                rows.append((text, None, None, line))
                continue
            key, value = m.group(1).upper(), m.group(2).strip()
            rows.append((text, key, value, line))
            if key in first:
                old = first[key][1]
                if not same_value(old, value, PARAM_UNIT.get(key, 'V')):
                    self.warn(line, "pin '%s': %s set twice ('%s' and '%s') - first one used, "
                              "second copied with //" % (name, m.group(1), old, value))
            else:
                first[key] = (idx, value, line, m.group(1))

        has_digital = any(k in first for k in DIGITAL_MAP)
        has_supply = SUPPLY_FORCE.upper() in first
        if has_digital and has_supply:
            self.warn(pblk.line, "pin '%s' has both VIx/VOx and %s - converted as digital pin, "
                      "supply lines copied with //" % (name, SUPPLY_FORCE))
            has_supply = False

        used = set()   # statement indexes that were converted
        if has_digital:
            pin = Pin(name, 'digital')
            for t2k, smt8 in DIGITAL_MAP.items():
                if t2k in first:
                    idx, value, line, orig = first[t2k]
                    pin.levels.append((smt8, self.value(value, t2k, orig, name, line, spec)))
                    used.add(idx)
        elif has_supply:
            pin = Pin(name, 'supply')
            idx, value, line, orig = first[SUPPLY_FORCE.upper()]
            pin.force = self.value(value, SUPPLY_FORCE.upper(), orig, name, line, spec)
            used.add(idx)
            if SUPPLY_VRANGE.upper() in first:
                idx, value, line, orig = first[SUPPLY_VRANGE.upper()]
                pin.vrange = self.value(value, SUPPLY_VRANGE.upper(), orig, name, line, spec)
                used.add(idx)
            else:
                self.warn(pblk.line, "supply pin '%s' has no %s - level.vrange not written"
                          % (name, SUPPLY_VRANGE))
            if SUPPLY_ICLAMP.upper() in first:
                idx, value, line, orig = first[SUPPLY_ICLAMP.upper()]
                pin.irange = pin.iclamp = self.value(value, SUPPLY_ICLAMP.upper(), orig, name,
                                                     line, spec)
                used.add(idx)
            else:
                self.warn(pblk.line, "supply pin '%s' has no %s - level.irange and iclamp not "
                          "written" % (name, SUPPLY_ICLAMP))
        else:
            pin = Pin(name, None)
            self.warn(pblk.line, "pin '%s' has no VIL/VIH/VOL/VOH and no %s - not converted, "
                      "all its lines copied with //" % (name, SUPPLY_FORCE))

        pin.comments = [text for i, (text, _, _, _) in enumerate(rows) if i not in used]
        return pin

    def value(self, expr, key, orig_name, pin_name, line, spec):
        unit = PARAM_UNIT.get(key, 'V')
        text, names, bare = convert_value(expr, unit)
        if bare and text.split()[0].lstrip('-') != '0':
            self.warn(line, "pin '%s': %s = %s has no unit - taken as %s"
                      % (pin_name, orig_name, expr.strip(), text))
        vtype = VAR_TYPE_FOR_UNIT[unit]
        for n in names:
            if n not in spec.vars:
                spec.vars[n] = vtype
            elif spec.vars[n] != vtype:
                self.warn(line, "variable '%s' is used as %s and as %s - declared as %s"
                          % (n, spec.vars[n], vtype, spec.vars[n]))
        return text


# ---------------------------------------------------------------------------
# Step 4: write the .spec text
# ---------------------------------------------------------------------------
def _comment(indent, text):
    return indent + '//' + text + ';'


def render_spec(spec, header):
    out = ['/**']
    for hl in header.splitlines() or ['']:
        out.append((' * ' + hl).rstrip())
    out.append(' */')
    out.append('spec %s {' % spec.name)
    out.append('')
    for name, vtype in spec.vars.items():
        out.append(IND1 + 'var %s %s;' % (vtype, name))
    if spec.has_kind('digital'):
        out.append(IND1 + 'set %s;' % LEVEL_SET_NAME)
    if spec.has_action():
        out.append('')
        out.append(IND1 + 'action %s;' % SUPPLY_ACTION_NAME)
    out.append('')

    for pin in spec.pins:
        if pin.kind == 'digital':
            out.append(IND1 + 'setup digInOut %s {' % pin.name)
            out.append(IND2 + 'set level %s {' % LEVEL_SET_NAME)
            for smt8, value in pin.levels:
                out.append(IND3 + '%s = %s;' % (smt8, value))
            if pin.comments:
                out.append('')
                out.extend(_comment(IND3, c) for c in pin.comments)
            out.append(IND2 + '}')
            out.append(IND1 + '}')
        elif pin.kind == 'supply':
            out.append(IND1 + 'setup dcVI %s {' % pin.name)
            if pin.vrange is not None:
                out.append(IND2 + 'level.vrange = %s;' % pin.vrange)
            if pin.irange is not None:
                out.append(IND2 + 'level.irange = %s;' % pin.irange)
            if pin.vrange is not None or pin.irange is not None:
                out.append('')
            out.append(IND2 + 'action vforce %s {' % SUPPLY_ACTION_NAME)
            out.append(IND3 + 'forceValue = %s;' % pin.force)
            if pin.iclamp is not None:
                out.append(IND3 + 'iclamp = %s;' % pin.iclamp)
            out.append(IND2 + '}')
            out.extend(_comment(IND2, c) for c in pin.comments)
            out.append(IND1 + '}')
        else:
            out.append(IND1 + '// pin %s: not converted (no VIL/VIH/VOL/VOH or %s)'
                       % (pin.name, SUPPLY_FORCE))
            out.append(IND1 + '//%s {' % pin.name)
            out.extend(_comment(IND2, c) for c in pin.comments)
            out.append(IND1 + '//}')

    if spec.comments:
        out.append('')
        out.extend(_comment(IND1, c) for c in spec.comments)
    out.append('}')
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
USAGE = """Usage:
  python3 lvl2spec.py <file>       convert only this file
  python3 lvl2spec.py <folder>     convert every %s file in this folder
Output folder (set inside the script): %s
"""


def resolve_output_dir():
    out_dir = os.path.expanduser(OUTPUT_DIR)
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), out_dir)
    return os.path.normpath(out_dir)


def collect_inputs(path, log):
    if os.path.isdir(path):
        exts = tuple(e.lower() for e in INPUT_EXTS)
        files = sorted(os.path.join(path, f) for f in os.listdir(path)
                       if f.lower().endswith(exts) and os.path.isfile(os.path.join(path, f)))
        if not files:
            log.error(path, 'no files ending with %s in this folder' % ' or '.join(INPUT_EXTS))
        return files
    if os.path.isfile(path):
        return [path]
    log.error(path, 'no such file or folder')
    return []


def check_file_matches_spec(path):
    with open(path, 'r', encoding='utf-8') as fh:
        m = SPEC_LINE_RE.search(fh.read())
    inside = m.group(1) if m else '?'
    return inside == os.path.basename(path)[:-len('.spec')], inside


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    out_dir = resolve_output_dir()
    if len(args) != 1 or args[0] in ('-h', '--help'):
        sys.stderr.write(USAGE % (' / '.join(INPUT_EXTS), out_dir))
        return 1

    log = Log()
    files = collect_inputs(args[0], log)
    if not files:
        return 1
    try:
        if not os.path.isdir(out_dir):
            os.makedirs(out_dir)
    except OSError as exc:
        log.error(out_dir, 'cannot create output folder: %s' % exc)
        return 1
    print('Output folder: %s' % out_dir)

    written = {}
    n_specs = 0
    for src in files:
        try:
            with open(src, 'r', encoding='utf-8', errors='replace') as fh:
                text = fh.read()
            if not re.search(r'^\s*Levels\b', strip_comments(text), re.MULTILINE):
                log.warn(src, 0, "no 'Levels' block - not a level file, skipped")
                continue
            specs = Converter(src, log).convert(text)
        except (ConvError, OSError) as exc:
            log.error(src, str(exc))
            continue

        for spec in specs:
            header = HEADER_TEXT.format(src=os.path.basename(src), name=spec.name)
            path = os.path.join(out_dir, spec.name + '.spec')
            if path in written:
                log.warn(src, 0, "'%s' was already made from %s in this run - overwritten"
                         % (os.path.basename(path), written[path]))
            try:
                with open(path, 'w', encoding='utf-8', newline='\n') as fh:
                    fh.write(render_spec(spec, header))
                ok, inside = check_file_matches_spec(path)
            except OSError as exc:
                log.error(src, 'cannot write %s: %s' % (path, exc))
                continue
            if not ok:
                log.error(src, "%s: file name does not match 'spec %s' inside it"
                          % (os.path.basename(path), inside))
                continue
            written[path] = src
            n_specs += 1
            print('OK  %s -> %s   (spec %s)' % (src, path, inside))

    print('Done: %d file(s) read, %d spec(s) written, %d warning(s), %d error(s)'
          % (len(files), n_specs, log.warnings, log.errors))
    return 1 if log.errors else 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tim2spec.py
===========
Convert T2K timing files (.tim) into Advantest V93000 SmarTest 8 (SMT8)
timing .spec files.

Mapping (taken from the reference conversion)
---------------------------------------------
  T2K .tim                                   SMT8 .spec
  -----------------------------------------  ---------------------------------------
  # anything after '#'                       ignored (comment)
  Timing <name> { ... }                      spec <name>{ ... }
  Period prd_<WT> { <per> ; }                set <WT>;
                                             var Time <per>;
                                             set timing <WT> { period = <per>; }
  Pin <pin> {                                setup digInOut <pin> {
      WaveformTable <WT> { ... }                 wavetable <WT> { xModes = 1; ... }
  }                                              set timing <WT> { ... }
                                             }
  { 0 {D@0.0nS,E2;} }                        0 : d2:0;              d2 = 0 ns;
  { L {Z@0.0nS,E1; L@per_40*0.3,E5;} }       L : d1:Z r5:L;         d1 = 0 ns;
                                                                    r5 = per_40*0.3;

  Drive   events D / U / Z on edge En  ->  d<n>:0 / d<n>:1 / d<n>:Z
  Receive events L / H / X on edge En  ->  r<n>:L / r<n>:H / r<n>:X
  (The edge NUMBER is kept: E5 -> d5 or r5.)

  Times : 0.0nS -> 0 ns, 12.50pS -> 12.5 ps, 1uS -> 1 us.
          Expressions such as per_40*0.3 are copied as they are.
  Vars  : every name used in a period or edge time (per_40, t_setup ...)
          is declared once at the top as "var Time <name>;".

Usage
-----
  1. Set OUTPUT_DIR below to the folder where the .spec files should go.
  2. Run with ONE argument, either a single file or a folder:

     python3 tim2spec.py /path/to/PhySdScanTiming.tim
         -> converts only that file

     python3 tim2spec.py /path/to/tim_folder
         -> converts every file in that folder whose name ends with .tim
            (sub-folders are not searched)

  Each spec is saved as OUTPUT_DIR/<TimingName>.spec (SMT8 wants the
  file name to match the spec name). The folder is created if missing.
  A relative OUTPUT_DIR (default ./spec_files) is created next to this
  script, whichever folder you run the command from.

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
# Destination folder for the generated .spec files.
#   Full path      : "/home/akhil/smt8_project/src/specs"
#   Home shortcut  : "~/specs"
#   Relative path  : "./spec_files"  -> made INSIDE THE FOLDER WHERE THIS
#                    SCRIPT IS SAVED, no matter which folder you run it from.
# The full path actually used is printed as "Output folder: ..." on every run.
OUTPUT_DIR = "./output"

# Text for the /** ... */ comment at the top of every spec.
# {src} = input file name, {name} = timing/spec name
HEADER_TEXT = "Converted from {src} (T2K Timing {name}) by tim2spec.py"

# In folder mode only files ending with this are converted (not case sensitive)
INPUT_EXT = ".tim"

# T2K event letter -> SMT8 drive action (placed on a 'd' edge)
DRIVE_EVENTS = OrderedDict([('D', '0'), ('U', '1'), ('Z', 'Z')])

# T2K event letter -> SMT8 receive action (placed on an 'r' edge)
RECEIVE_EVENTS = OrderedDict([('L', 'L'), ('H', 'H'), ('X', 'X')])

# Period name = PERIOD_PREFIX + wavetable name  (Period prd_TSET1 -> TSET1)
PERIOD_PREFIX = 'prd_'

# Unit given to a time that is a bare number with no unit ("@5" -> "5 ns")
DEFAULT_TIME_UNIT = 'ns'

# SMT8 type used for every variable found in the timing expressions
VAR_TYPE = 'Time'

# Edges that exist on the tester: d1..d8 (drive) and r1..r8 (receive).
# When one E label has two different times, the extra time is moved to
# another unused edge inside this range.
MAX_EDGES = {'d': 8, 'r': 8}

# Indentation, same as the reference .spec
IND_TOP = ' ' * 4     # set / var / setup digInOut lines
IND_BLOCK = ' ' * 8   # wavetable / set timing lines
IND_WAVE = ' ' * 10   # lines inside wavetable { }
IND_TIME = ' ' * 12   # lines inside set timing { }



# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------
class Log(object):
    """Collects warnings so the run can finish and report everything at once."""

    def __init__(self):
        self.warnings = 0
        self.errors = 0
        self.notes = 0

    def warn(self, src, line, msg):
        self.warnings += 1
        where = '%s:%d' % (src, line) if line else src
        sys.stdout.flush()
        sys.stderr.write('WARNING [%s] %s\n' % (where, msg))

    def note(self, src, line, msg):
        """Information only - the output is correct, just renumbered."""
        self.notes += 1
        sys.stdout.write('NOTE    [%s:%d] %s\n' % (src, line, msg))

    def error(self, src, msg):
        self.errors += 1
        sys.stdout.flush()
        sys.stderr.write('ERROR   [%s] %s\n' % (src, msg))


class ConvError(Exception):
    pass


# ---------------------------------------------------------------------------
# Step 1: read the .tim text into a tree of { } blocks
# ---------------------------------------------------------------------------
class Block(object):
    """One '<header> { ... }' block.

    header     : text in front of '{', e.g. 'Pin smb_clk', 'WaveformTable TSET1',
                 '0' (a waveform character) or '' (anonymous block)
    statements : ';'-terminated text directly inside the block
    children   : nested blocks, in file order
    """

    def __init__(self, header, line):
        self.header = header
        self.line = line
        parts = header.split(None, 1)
        self.keyword = parts[0] if parts else ''
        self.name = parts[1].strip() if len(parts) > 1 else ''
        self.statements = []
        self.children = []

    def find_all(self, keyword):
        """Every block below this one whose first word is `keyword`."""
        found = []
        for child in self.children:
            if child.keyword == keyword:
                found.append(child)
            found.extend(child.find_all(keyword))
        return found


def all_statements(block):
    """Every statement inside a block and all blocks below it."""
    out = list(block.statements)
    for child in block.children:
        out.extend(all_statements(child))
    return out


def strip_comments(text):
    # '#' starts a comment that runs to the end of the line
    return re.sub(r'#[^\n]*', '', text)


def _add_statements(block, text):
    for stmt in text.split(';'):
        stmt = ' '.join(stmt.split())
        if stmt:
            block.statements.append(stmt)


def parse_blocks(text):
    text = strip_comments(text)
    root = Block('', 1)
    stack = [root]
    pending = []
    line = 1
    for m in re.finditer(r'[{}]|[^{}]+', text):
        tok = m.group(0)
        if tok == '{':
            chunk = ''.join(pending)
            pending = []
            # text after the last ';' is this block's header
            before, _, header = chunk.rpartition(';')
            _add_statements(stack[-1], before)
            blk = Block(' '.join(header.split()), line)
            stack[-1].children.append(blk)
            stack.append(blk)
        elif tok == '}':
            _add_statements(stack[-1], ''.join(pending))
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
    _add_statements(root, ''.join(pending))
    return root


# ---------------------------------------------------------------------------
# Step 2: time expressions
# ---------------------------------------------------------------------------
_NUM = r'(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
# number + unit, e.g. 0.0nS, 12.5 pS, 1uS, 3mS, 2S
UNIT_RE = re.compile(r'(?<![\w.])(' + _NUM + r')\s*([pnumPNUM]?)[sS](?!\w)')
PLAIN_NUM_RE = re.compile(r'^[-+]?' + _NUM + r'$')
IDENT_RE = re.compile(r'(?<![\w.])[A-Za-z_]\w*')
EVENT_RE = re.compile(r'^([A-Za-z](?:\s*/\s*[A-Za-z])*)\s*@\s*(.+?)\s*,\s*[Ee](\d+)$')
SMT8_NAME_RE = re.compile(r'^[A-Za-z_]\w*$')
SPEC_LINE_RE = re.compile(r'^\s*spec\s+([A-Za-z_]\w*)\s*\{', re.MULTILINE)


def safe_spec_name(name):
    """Spec name that is valid in SMT8 and safe as a Linux file name.
    'PhySdScanTiming_Time' stays as it is; 'My-Tim.v2' -> 'My_Tim_v2'."""
    if SMT8_NAME_RE.match(name):
        return name
    name = re.sub(r'\W', '_', name)
    if not name or name[0].isdigit():
        name = '_' + name
    return name


def tidy_number(num):
    """'0.0' -> '0', '12.50' -> '12.5', '.5' -> '0.5' (exponent forms kept)."""
    if 'e' in num.lower():
        return num
    if '.' in num:
        num = num.rstrip('0').rstrip('.')
    if num.startswith('.'):
        num = '0' + num
    return num or '0'


def convert_time(expr):
    """Returns (smt8_text, variable_names, had_bare_number)."""
    expr = ' '.join(expr.split())
    if PLAIN_NUM_RE.match(expr):
        sign = expr[0] if expr[0] in '+-' else ''
        num = tidy_number(expr.lstrip('+-'))
        if sign == '+':
            sign = ''
        return '%s%s %s' % (sign, num, DEFAULT_TIME_UNIT), [], float(num) != 0.0

    text = UNIT_RE.sub(
        lambda m: '%s %ss' % (tidy_number(m.group(1)), m.group(2).lower()), expr)
    names = IDENT_RE.findall(UNIT_RE.sub(' ', expr))
    return text, names, False


# ---------------------------------------------------------------------------
# Step 3: build the spec model
# ---------------------------------------------------------------------------
class WaveTable(object):
    def __init__(self, name, period):
        self.name = name
        self.period = period
        self.entries = OrderedDict()   # char -> ['d1:Z', 'r5:L']
        self.edges = {}                # ('d', 1) -> '0 ns'
        self.reserved = set()          # every E number written in this table

    def sorted_edges(self):
        keys = sorted(self.edges, key=lambda k: (0 if k[0] == 'd' else 1, k[1]))
        return [(k, self.edges[k]) for k in keys]


class PinSetup(object):
    def __init__(self, name):
        self.name = name
        self.tables = []


class Spec(object):
    def __init__(self, name):
        self.name = name
        self.sets = []      # TSET1, TSET2 ... in first-seen order
        self.vars = []      # per_40, ... in first-seen order
        self.pins = []

    def add_set(self, name):
        if name not in self.sets:
            self.sets.append(name)

    def add_vars(self, names):
        for n in names:
            if n not in self.vars:
                self.vars.append(n)


class Converter(object):
    def __init__(self, src, log):
        self.src = src
        self.log = log

    def warn(self, line, msg):
        self.log.warn(self.src, line, msg)

    # -- whole file ---------------------------------------------------------
    def convert(self, text):
        root = parse_blocks(text)
        timings = root.find_all('Timing')
        if not timings:
            raise ConvError("no 'Timing <name> { ... }' block found")
        return [self.convert_timing(t) for t in timings]

    # -- one Timing block -> one spec ---------------------------------------
    def convert_timing(self, tblk):
        if not tblk.name:
            raise ConvError("line %d: 'Timing' block has no name" % tblk.line)
        spec = Spec(safe_spec_name(tblk.name))
        if spec.name != tblk.name:
            self.warn(tblk.line, "timing name '%s' is not a valid SMT8 name - spec and file "
                      "renamed to '%s'" % (tblk.name, spec.name))

        all_periods = self.collect_periods(tblk)
        domains = tblk.find_all('Domain') or [tblk]
        for dom in domains:
            local_periods = self.collect_periods(dom)
            for pin_blk in dom.find_all('Pin'):
                pin = self.convert_pin(pin_blk, spec, local_periods, all_periods)
                if pin.tables:
                    spec.pins.append(pin)
                else:
                    self.warn(pin_blk.line, "pin '%s' has no usable WaveformTable - skipped"
                              % pin_blk.name)
        if not spec.pins:
            self.warn(tblk.line, "timing '%s' produced no pins" % spec.name)
        return spec

    def collect_periods(self, blk):
        periods = OrderedDict()
        for p in blk.find_all('Period'):
            if not p.statements:
                self.warn(p.line, "Period '%s' has no value - ignored" % p.name)
                continue
            if len(p.statements) > 1:
                self.warn(p.line, "Period '%s' has more than one value - first one used" % p.name)
            periods[p.name] = (p.statements[0], p.line)
        return periods

    def find_period(self, wt_name, local_periods, all_periods, line):
        for table in (local_periods, all_periods):
            for key in (PERIOD_PREFIX + wt_name, wt_name):
                if key in table:
                    return table[key]
        if len(all_periods) == 1:
            pname, value = list(all_periods.items())[0]
            self.warn(line, "no period named '%s%s' - using the only period '%s'"
                      % (PERIOD_PREFIX, wt_name, pname))
            return value
        return None

    # -- Pin block ----------------------------------------------------------
    def convert_pin(self, pin_blk, spec, local_periods, all_periods):
        pin = PinSetup(pin_blk.name)
        for wt_blk in pin_blk.children:
            if wt_blk.keyword != 'WaveformTable':
                continue
            per = self.find_period(wt_blk.name, local_periods, all_periods, wt_blk.line)
            if per is None:
                self.warn(wt_blk.line, "pin '%s': no Period found for WaveformTable '%s' "
                          "- table skipped" % (pin.name, wt_blk.name))
                continue
            per_text, per_vars, bare = convert_time(per[0])
            if bare:
                self.warn(per[1], "period '%s' has no unit - assumed %s"
                          % (per[0], DEFAULT_TIME_UNIT))
            table = WaveTable(wt_blk.name, per_text)
            table.reserved = set(int(n) for n in re.findall(
                r',\s*[Ee](\d+)\s*$', '\n'.join(all_statements(wt_blk)), re.MULTILINE))
            spec.add_vars(per_vars)
            for entry in wt_blk.children:
                self.convert_entry(entry, pin.name, table, spec)
            if table.entries:
                spec.add_set(table.name)
                pin.tables.append(table)
            else:
                self.warn(wt_blk.line, "pin '%s' WaveformTable '%s' has no entries - skipped"
                          % (pin.name, wt_blk.name))
        return pin

    # -- one waveform entry  { 0/1 { D/U@0.0nS,E2; } } ------------------------
    def convert_entry(self, entry, pin_name, table, spec):
        line = entry.line
        if entry.header or len(entry.children) != 1 or entry.statements:
            self.warn(line, "pin '%s': unexpected text '%s' in WaveformTable - ignored"
                      % (pin_name, entry.header or ' '.join(entry.statements)))
            return
        wave = entry.children[0]
        char_spec = wave.header
        if '[' in char_spec:
            self.warn(line, "pin '%s': '%s' is a 2nd-cycle (xModes 2) entry - not supported, skipped"
                      % (pin_name, char_spec))
            return
        if not wave.statements:
            self.warn(line, "pin '%s': character '%s' has no events - skipped"
                      % (pin_name, char_spec))
            return

        chars = [c.strip() for c in char_spec.split('/')]
        events = []
        for ev in wave.statements:
            m = EVENT_RE.match(ev)
            if not m:
                self.warn(line, "pin '%s' char '%s': cannot read event '%s' "
                          "(expected STATE@TIME,En) - entry skipped" % (pin_name, char_spec, ev))
                return
            states = [s.strip() for s in m.group(1).split('/')]
            if len(states) not in (1, len(chars)):
                self.warn(line, "pin '%s': %d characters '%s' but %d states in '%s' - entry skipped"
                          % (pin_name, len(chars), char_spec, len(states), ev))
                return
            events.append((states, m.group(2), int(m.group(3))))

        for i, ch in enumerate(chars):
            actions = self.convert_char(ch, i, events, pin_name, table, spec, line)
            if actions is None:
                continue
            if ch in table.entries:
                self.warn(line, "pin '%s': character '%s' defined twice in '%s' - first one kept"
                          % (pin_name, ch, table.name))
                continue
            if len(ch) != 1:
                self.warn(line, "pin '%s': wave character '%s' is longer than one letter"
                          % (pin_name, ch))
            table.entries[ch] = actions

    def convert_char(self, ch, idx, events, pin_name, table, spec, line):
        parsed = []
        for states, time_expr, num in events:
            state = states[idx] if len(states) > 1 else states[0]
            if state in DRIVE_EVENTS:
                kind, value = 'd', DRIVE_EVENTS[state]
            elif state in RECEIVE_EVENTS:
                kind, value = 'r', RECEIVE_EVENTS[state]
            else:
                self.warn(line, "pin '%s' char '%s': event '%s' is not in DRIVE_EVENTS or "
                          "RECEIVE_EVENTS - character skipped (add it at the top of the script)"
                          % (pin_name, ch, state))
                return None
            text, names, bare = convert_time(time_expr)
            if bare:
                self.warn(line, "pin '%s' char '%s': time '%s' has no unit - assumed %s"
                          % (pin_name, ch, time_expr, DEFAULT_TIME_UNIT))
            parsed.append((kind, value, num, text, names))

        actions = []
        notes = []
        all_names = []
        saved_edges = dict(table.edges)   # put back if this character fails
        used_here = set()                 # edges already used by THIS character
        for kind, value, num, text, names in parsed:
            new = pick_edge(table, kind, num, text, used_here)
            if new is None:
                table.edges = saved_edges
                self.log.error(self.src, "line %d: pin '%s' %s char '%s': no free %s edge for "
                               "E%d at '%s' - %s1..%s%d are all used with other times. "
                               "Character left out of the spec."
                               % (line, pin_name, table.name, ch, kind, num, text,
                                  kind, kind, MAX_EDGES[kind]))
                return None
            if new != num:
                why = ("%s%d does not exist" % (kind, num) if num > MAX_EDGES[kind]
                       else "%s%d is already '%s'" % (kind, num, table.edges.get((kind, num))))
                notes.append("pin '%s' %s char '%s': E%d at '%s' -> %s%d  (%s)"
                             % (pin_name, table.name, ch, num, text, kind, new, why))
            table.edges[(kind, new)] = text
            used_here.add((kind, new))
            actions.append('%s%d:%s' % (kind, new, value))
            all_names.extend(names)
        for msg in notes:
            self.log.note(self.src, line, msg)
        spec.add_vars(all_names)
        return actions


def _same_time(a, b):
    return a.replace(' ', '') == b.replace(' ', '')


def pick_edge(table, kind, num, text, used_here):
    """Choose the SMT8 edge number for event 'En at time text'.

    In T2K an edge label (E1, E2 ...) can have a different time in each
    character.  In SMT8 one edge (d1, d2 ...) has ONE time for the whole
    wavetable of a pin, and only d1..d8 / r1..r8 exist.  So:
      1. use the same number as E (d1 for E1) if it is within 1..8 and that
         edge is still free or already has this same time  -> normal case
      2. else reuse another edge of the same kind that already has this
         exact time
      3. else take an unused edge number within 1..8, preferring numbers
         that no other E label in this table needs
      4. all 8 taken -> return None (caller reports an error)
    """
    limit = MAX_EDGES[kind]
    key = (kind, num)
    if 1 <= num <= limit and key not in used_here and (
            key not in table.edges or _same_time(table.edges[key], text)):
        return num
    for (k, n) in sorted(table.edges):
        if k == kind and (k, n) not in used_here and _same_time(table.edges[(k, n)], text):
            return n
    free = [n for n in range(1, limit + 1)
            if (kind, n) not in table.edges and (kind, n) not in used_here]
    for n in free:
        if n not in table.reserved:
            return n
    return free[0] if free else None


# ---------------------------------------------------------------------------
# Step 4: write the .spec text
# ---------------------------------------------------------------------------
def render_spec(spec, header):
    out = ['/**']
    for hl in header.splitlines() or ['']:
        out.append((' * ' + hl).rstrip())
    out.append(' */')
    out.append('spec %s{' % spec.name)
    out.append('')
    for s in spec.sets:
        out.append(IND_TOP + 'set %s;' % s)
    for v in spec.vars:
        out.append(IND_TOP + 'var %s %s;' % (VAR_TYPE, v))
    out.append('')
    for pin in spec.pins:
        out.append(IND_TOP + 'setup digInOut %s {' % pin.name)
        for t in pin.tables:
            out.append(IND_BLOCK + 'wavetable %s {' % t.name)
            out.append(IND_WAVE + 'xModes = 1;')
            out.append('')
            for ch, actions in t.entries.items():
                out.append(IND_WAVE + '%s : %s;' % (ch, ' '.join(actions)))
            out.append(IND_BLOCK + '}')
            out.append(IND_BLOCK + 'set timing %s {' % t.name)
            out.append(IND_TIME + 'period = %s;' % t.period)
            for (kind, num), text in t.sorted_edges():
                out.append(IND_TIME + '%s%d = %s;' % (kind, num, text))
            out.append(IND_BLOCK + '}')
        out.append(IND_TOP + '}')
    out.append('}')
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
USAGE = """Usage:
  python3 tim2spec.py <file.tim>      convert only this file
  python3 tim2spec.py <folder>        convert every *%s file in this folder
Output folder (set inside the script): %s
"""


def collect_inputs(path, log):
    """One file -> [that file].  A folder -> every file in it ending with INPUT_EXT."""
    if os.path.isdir(path):
        files = sorted(
            os.path.join(path, f) for f in os.listdir(path)
            if f.lower().endswith(INPUT_EXT.lower()) and os.path.isfile(os.path.join(path, f)))
        if not files:
            log.error(path, 'no files ending with %s in this folder' % INPUT_EXT)
        return files
    if os.path.isfile(path):
        return [path]
    log.error(path, 'no such file or folder')
    return []


def resolve_output_dir():
    """Full path of OUTPUT_DIR. A relative path is taken from the folder that
    holds this script, so the result does not depend on where you run it."""
    out_dir = os.path.expanduser(OUTPUT_DIR)
    if not os.path.isabs(out_dir):
        script_dir = os.path.dirname(os.path.realpath(__file__))
        out_dir = os.path.join(script_dir, out_dir)
    return os.path.normpath(out_dir)


def check_file_matches_spec(path):
    """Read the written file back: the name after 'spec' must equal the
    file name without '.spec'.  Returns (ok, name_found_inside)."""
    with open(path, 'r', encoding='utf-8') as fh:
        m = SPEC_LINE_RE.search(fh.read())
    inside = m.group(1) if m else '?'
    expected = os.path.basename(path)[:-len('.spec')]
    return inside == expected, inside


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    out_dir = resolve_output_dir()
    if len(args) != 1 or args[0] in ('-h', '--help'):
        sys.stderr.write(USAGE % (INPUT_EXT, out_dir))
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

    written = {}   # output path -> input file it came from
    n_specs = 0
    for src in files:
        try:
            with open(src, 'r', encoding='utf-8', errors='replace') as fh:
                text = fh.read()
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

    print('Done: %d file(s) read, %d spec(s) written, %d note(s), %d warning(s), %d error(s)'
          % (len(files), n_specs, log.notes, log.warnings, log.errors))
    return 1 if log.errors else 0


if __name__ == '__main__':
    sys.exit(main())

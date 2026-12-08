/**
 * Converted from Levels_AnalogNomLev.spec (T2K Levels Levels_AnalogNomLev) by lvl2spec.py
 */
spec Levels_AnalogNomLev {

    var Voltage v33nom;
    var Voltage Xtal1Vih;
    var Voltage v0p9nom;
    set level1;

    action Supplyaction;

    setup digInOut AllDigPinsNoXtalNoDiffNoled1 {
        set level level1 {
            vih = v33nom;
            vil = 0 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //VCL = ClampV *  -1.0;
            //VCH = v33nom + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut reg_pd_ctrl {
        set level level1 {
            vih = v33nom;
            vil = 0 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //FIXH = v33nom;
            //VCL = ClampV *  -1.0;
            //VCH = v33nom + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut Mux_Sel {
        set level level1 {
            vih = v33nom;
            vil = 0 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //VCL = ClampV *  -1.0;
            //VCH = v33nom + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut PulUpOutput {
        set level level1 {
            vih = 3.3 V;
            vil = 0 V;
            vol = 1.45 V;
            voh = 1.45 V;

            //TermVRef = 3.3;
            //VCL = -0.9;
            //VCH = 3.8;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut xtal1 {
        set level level1 {
            vih = 1.8 V;
            vil = 0 V;
            vol = Xtal1Vih;
            voh = Xtal1Vih;

            //VCL = ClampV *  -1.0;
            //VCH = Xtal1Vih + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut xtal2 {
        set level level1 {
            vih = 0.3 V;
            vil = 0.1 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //VCL = ClampV *  -1.0;
            //VCH = v33nom + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut MDI_P {
        set level level1 {
            vih = 2.2 V;
            vil = 1.65 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //VCL = ClampV *  -1.0;
            //VCH = v33nom + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut MDI_N {
        set level level1 {
            vih = 1.65 V;
            vil = 1.1 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //VCL = ClampV *  -1.0;
            //VCH = v33nom + ClampV;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut DiffOuts {
        set level level1 {
            vih = 0.9 V;
            vil = 0 V;
            vol = 0.45 V;
            voh = 0.45 V;

            //TermVRef = 0.45;
            //VCL = 0.0V - ClampV;
            //VCH = 3.0;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut DiffIns {
        set level level1 {
            vih = 1 V;
            vil = 0 V;
            vol = 0 V;
            voh = 0.9 V;

            //VCL = 0.0V - ClampV;
            //VCH = 3.0;
            //PinOutRelay = CLOSE;
        }
    }
    setup digInOut AllFetGates {
        set level level1 {
            vih = 5.8 V;
            vil = 0 V;
            vol = v33nom * 0.5;
            voh = v33nom * 0.5;

            //VCL = ClampV *  -1.0;
            //VCH = ClampMaxV;
            //PinOutRelay = CLOSE;
        }
    }
    setup dcVI dvddh {
        level.vrange = 8 V;
        level.irange = 500 mA;

        action vforce Supplyaction {
            forceValue = v33nom;
            iclamp = 500 mA;
        }
        //OPMode = VSIM;
        //IClampLo = -500mA;
        //IMRange = 50mA;
        //IClampHi = 0.2;
        //DpsRelay = CLOSE;
    }
    setup dcVI dvddl {
        level.vrange = 8 V;
        level.irange = 500 mA;

        action vforce Supplyaction {
            forceValue = v0p9nom;
            iclamp = 500 mA;
        }
        //OPMode = VSIM;
        //IClampLo = -500mA;
        //IMRange = 0.5;
        //IClampHi = 0.5;
        //DpsRelay = CLOSE;
    }
    setup dcVI avddh {
        level.vrange = 4 V;
        level.irange = 200 mA;

        action vforce Supplyaction {
            forceValue = v33nom;
            iclamp = 200 mA;
        }
        //OPMode = VSIM;
        //IClampLo = -200mA;
        //IMRange = 0.2;
        //IClampHi = 0.2;
        //PMURelay = CLOSE;
    }
    setup dcVI avddsvr {
        level.vrange = 8 V;
        level.irange = 500 mA;

        action vforce Supplyaction {
            forceValue = v33nom;
            iclamp = 500 mA;
        }
        //OPMode = VSIM;
        //IClampLo = -500mA;
        //IMRange = 250mA;
        //IClampHi = 0.5;
        //DpsRelay = CLOSE;
    }

    //PowerSequence PowerSeqOn_General;
}

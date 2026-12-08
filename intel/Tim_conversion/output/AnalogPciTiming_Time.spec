/**
 * Converted from CVA2.xlsm_ClarkvilleB_AnalogPciTiming.tim (T2K Timing AnalogPciTiming_Time) by tim2spec.py
 */
spec AnalogPciTiming_Time{

    set wft_Analog;
    set wft_TSET1;
    var Time per_40;
    var Time per_100;

    setup digInOut gpio_0 {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut lanwake_n {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut jtag_tck {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0 d2:0;
          1 : d1:1 d2:0;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = per_100*0.5;
            d2 = per_100;
        }
    }
    setup digInOut jtag_tdi {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z;
          H : d4:Z;
          X : d4:Z;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
            d4 = 0 ns;
        }
    }
    setup digInOut jtag_tdo {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z r6:L;
          H : d4:Z r5:H;
          X : d4:Z r6:X;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
            d4 = 0 ns;
            r5 = per_100*0.9;
            r6 = per_100*0.9;
        }
    }
    setup digInOut jtag_tms {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut lan_pwr_goodn {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut led0 {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut led1 {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z r6:L;
          H : d4:Z r5:H;
          X : d4:Z r6:X;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
            d4 = 0 ns;
            r5 = 0 ns;
            r6 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z r6:L;
          H : d4:Z r5:H;
          X : d4:Z r6:X;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
            d4 = 0 ns;
            r5 = 0 ns;
            r6 = 0 ns;
        }
    }
    setup digInOut led2 {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut pcie_clk_req {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut pcie_rstn {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut smb_clk {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = per_40*0.25;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut smb_dat {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z r6:L;
          H : d4:Z r5:H;
          X : d4:Z r6:X;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
            d4 = 0 ns;
            r5 = per_40*0.5;
            r6 = per_40*0.5;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut test_en {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut xtal1 {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:1 d2:0;
          1 : d1:1 d2:0;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
            d2 = per_40*0.5;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:1 d2:0;
          1 : d1:1 d2:0;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
            d2 = per_40*0.5;
        }
    }
    setup digInOut xtal2 {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z;
          H : d4:Z;
          X : d4:Z;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
            d4 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
          L : d4:Z;
          H : d4:Z;
          X : d4:Z;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
            d4 = 0 ns;
        }
    }
    setup digInOut pe_clkp {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:1 d2:0;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 s;
            d2 = 5 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:1 d2:0;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 s;
            d2 = 5 ns;
        }
    }
    setup digInOut pe_clkn {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0 d2:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 s;
            d2 = 5 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0 d2:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 s;
            d2 = 5 ns;
        }
    }
    setup digInOut kmrn_r_p {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut kmrn_r_n {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = 0 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0;
          1 : d1:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = 0 ns;
        }
    }
    setup digInOut MDI_P {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0 d2:0;
          1 : d1:1 d2:0;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = per_40*0.25;
            d2 = 26 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0 d2:0;
          1 : d1:1 d2:0;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = per_40*0.25;
            d2 = 26 ns;
        }
    }
    setup digInOut MDI_N {
        wavetable wft_Analog {
          xModes = 1;

          0 : d1:0 d2:1;
          1 : d1:1 d2:1;
        }
        set timing wft_Analog {
            period = per_40;
            d1 = per_40*0.25;
            d2 = 26 ns;
        }
        wavetable wft_TSET1 {
          xModes = 1;

          0 : d1:0 d2:1;
          1 : d1:1 d2:1;
        }
        set timing wft_TSET1 {
            period = per_100;
            d1 = per_40*0.25;
            d2 = 26 ns;
        }
    }
}

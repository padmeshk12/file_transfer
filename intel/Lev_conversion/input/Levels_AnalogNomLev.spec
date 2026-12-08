Levels Levels_AnalogNomLev
{
	NonSequential
	{
		#AllDigPinsNoXtalNoDiff
		AllDigPinsNoXtalNoDiffNoled1
		{
			VIL = 0.0V;
			VIH = v33nom;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			#VRef = v33nom * 0.5;
			VCL = ClampV *  -1.0;
			VCH = v33nom + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		reg_pd_ctrl
		{
			VIL = 0.0V;
			VIH = v33nom;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			FIXH = v33nom; #EDIT!
			#VRef = v33nom * 0.5;
			VCL = ClampV *  -1.0;
			VCH = v33nom + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		Mux_Sel
		{
			VIL = 0.0V;
			VIH = v33nom;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			#VRef = v33nom * 0.5;
			VCL = ClampV *  -1.0;
			VCH = v33nom + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		PulUpOutput
		{
			VIL = 0.0V;
			VIH = 3.3;
			VOL = 1.45;
			VOH = 1.45;
			# VCmpMain = 0;
			TermVRef = 3.3;
			VCL = -0.9;
			VCH = 3.8;
			# DriverMode = Largeswing - VT;
			PinOutRelay = CLOSE;
		}

		xtal1
		{
			VIL = 0.0V;
			VIH = 1.8;
			VOL = Xtal1Vih;
			VOH = Xtal1Vih;
			# VCmpMain = 0;
			#VRef = Xtal1Vih;
			VCL = ClampV *  -1.0;
			VCH = Xtal1Vih + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		xtal2
		{
			VIL = 0.1;
			VIH = 0.3;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			#VRef = v33nom * 0.5;
			VCL = ClampV *  -1.0;
			VCH = v33nom + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		MDI_P
		{
			VIL = 1.65;
			VIH = 2.2;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			#VRef = 1.65;
			VCL = ClampV *  -1.0;
			VCH = v33nom + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		MDI_N
		{
			VIL = 1.1;
			VIH = 1.65;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			#VRef = 1.65;
			VCL = ClampV *  -1.0;
			VCH = v33nom + ClampV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		DiffOuts
		{
			VIL = 0.0V;
			VIH = 0.9;
			VOL = 0.45;
			VOH = 0.45;
			# VCmpMain = 0;
			TermVRef = 0.45;
			VCL = 0.0V - ClampV;
			VCH = 3.0;
			# DriverMode = Largeswing - VT;
			PinOutRelay = CLOSE;
		}

		DiffIns
		{
			VIL = 0.0V;
			VIH = 1.0;
			VOL = 0.0;
			VOH = 0.9;
			# VCmpMain = 0;
			#VRef = 0.8;
			VCL = 0.0V - ClampV;
			VCH = 3.0;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}

		AllFetGates
		{
			VIL = 0.0V;
			VIH = 5.8;
			VOL = v33nom * 0.5;
			VOH = v33nom * 0.5;
			# VCmpMain = 0;
			#VRef = v33nom * 0.5;
			VCL = ClampV *  -1.0;
			VCH = ClampMaxV;
			# DriverMode = Largeswing - HiZ;
			PinOutRelay = CLOSE;
		}
		
		dvddh
		{
			OPMode = VSIM;
			IClampHi = 500mA;
			IClampLo = -500mA;
			VSRange = 8V;
			VForce = v33nom;
			IMRange = 50mA;		#added for PwrMeasFlow
			IClampHi = 0.2;
			#BypassCapacitor = CLOSE;
			DpsRelay = CLOSE;
		}

		dvddl
		{
			OPMode = VSIM;
			IClampHi = 500mA;
			IClampLo = -500mA;
			VSRange = 8V;
			VForce = v0p9nom;
			# Valt = v0p9nom;
			IMRange = 0.5;
			IClampHi = 0.5;
			#BypassCapacitor = CLOSE;
			DpsRelay = CLOSE;
		}
		avddh
		{
			OPMode = VSIM;
			IClampHi = 200mA;
			IClampLo = -200mA;
			VSRange = 4V;
			VForce = v33nom;
			# Valt = v33nom;
			IMRange = 0.2;
			IClampHi = 0.2;
			#BypassCapacitor = CLOSE;
			PMURelay = CLOSE;
		}
		avddsvr
		{
			OPMode = VSIM;
			IClampHi = 500mA;
			IClampLo = -500mA;
			VSRange = 8V;
			VForce = v33nom;
			IMRange = 250mA;		#added for PwrMeasFlow
			IClampHi = 0.5;
			#BypassCapacitor = CLOSE;
			DpsRelay = CLOSE;
		}
	}

	PowerSequence PowerSeqOn_General;
}

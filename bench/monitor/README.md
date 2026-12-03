# K+1 online monitor

Run `python monitor.py` for the synthetic self-test. For commissioning, pass reference scenes to `calibrate`; select the same observation window length and sampling mode in `KPlus1Monitor`. At deployment, pass the difference between the selected beam and the strongest probe in dB, plus the corresponding prediction from the lookup. The monitor returns a warm-up, keep-record or fallback action. See the module docstring for the API and the definitions of the two window tests.

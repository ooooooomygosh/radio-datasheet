# Random probe reference

Use `python layout_reference.py sweeps.npy --legal 0,1,2,3 --probes 0,2` for a four-column receiver. Inputs are full, positive, finite linear-power sweeps. Use explicit native IDs for each receiver. The full measured maximum supplies the reference even if the edge beams are ineligible. The CLI prints frame means; the Python function returns per-frame arrays for scene weighting.

For K probes sampled uniformly without replacement from M eligible beams, the probability that rank r (zero-based) is the best sampled rank is C(M−r−1,K−1)/C(M,K). If g beams are within a loss threshold, the probability of missing all g is C(M−g,K)/C(M,K). The output compares this distribution with the strongest probe of the specified fixed layout at 1 and 3 dB.

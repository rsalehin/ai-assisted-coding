# Step 1: the model's assumption list (prepared example)

Answer to `prompts/1-assumptions-first.md` for the vague request. The
wording varies between models and between runs; the content is similar.

| The model's assumption | Stated in the request? | Decision for the specification (Step 2a) |
|---|---|---|
| Sign convention S proportional to nu^-alpha | no, assumed | S = S0 (nu / 1 GHz)^alpha, steep spectra have alpha < 0 |
| Straight-line fit in log-log space | no, assumed | yes, log10 |
| All points weighted equally | no, assumed | weights from the flux errors, propagated to log10(S) |
| Frequencies in Hz, flux densities in Jy, as plain numbers | no, assumed | astropy Quantities, any unit |
| Return only alpha | no, assumed | alpha, its 1-sigma uncertainty, and S0 at 1 GHz |
| Non-positive flux values do not occur | no, assumed | raise ValueError |
| Several frequencies and flux densities as input | yes | unchanged |

Every row marked "assumed" is a decision. Four of them are exactly the
silent decisions of the vague answer (`0-vague-answer.py`).

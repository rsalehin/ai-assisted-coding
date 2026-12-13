# Step 2a: specify (answer every assumption)

Write the answers to the assumption list into the request. Every decision
you leave out is made by the model. The last line, Acceptance, lists the
cases whose answer you know; they become the tests in Step 2b.

```text
Write a Python function {name}.

What it computes: {quantity}, from {method or equation}.
Convention: {e.g. S = S0 * (nu/nu0)**alpha, so steep spectra have alpha < 0}.
Inputs:  {name}: {type}, shape {shape}, unit {unit}; {special values}.
Outputs: {name}: {type}, unit {unit}; include the 1-sigma uncertainty.
Method:  {e.g. weighted least squares in log10 space, weights from errors}.
Edge cases: {e.g. raise ValueError for non-positive flux}.
Libraries: {e.g. numpy and astropy only}.
Acceptance: {cases with a known answer: hand calculation, limits,
            simulations with known input, identities, statistics}.
```

The filled-in specification for the example is `docs/spec.md`.

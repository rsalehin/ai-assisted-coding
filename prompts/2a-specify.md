# Step 2a: specify (answer every assumption)

The specification is the source of truth (spec-driven development): the
tests are derived from it and the code from the tests. When the intent
changes, change the specification first, then the tests, then the code.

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
Out of scope: {what this function does not do}.
Reference: {equation, paper or book the method comes from}.
Acceptance: {cases with a known answer: hand calculation, limits,
            simulations with known input, identities, statistics}.
```

The filled-in specification for the example is `docs/spec.md`.

## What makes a specification good

| A good specification... | In the example |
|---|---|
| states the decisions, not the code | sign, weights, units, uncertainty |
| names conventions explicitly | S = S0 (nu / 1 GHz)^alpha, steep spectra alpha < 0 |
| gives a contract for inputs and outputs | Quantities with any unit, shape (n,); alpha, sigma, S0 returned |
| says what happens with bad input | TypeError for bare numbers, ValueError for non-positive flux |
| is testable | every requirement has a case with a known answer (Acceptance) |
| is small | one function, not an analysis |
| says what is out of scope | no curved spectra, no spectral breaks, no upper limits |
| names its source | Bevington & Robinson (weighted least squares, error propagation) |
| is versioned and reviewed like code | docs/spec.md, under Git |

A requirement without a test is a wish. A test without a requirement means
the specification is missing a line.

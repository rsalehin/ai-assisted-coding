# Step 2b: write the tests first, in a separate session

Open a NEW chat (or session) that has not seen any code. A session that
wrote code shares its reading of the specification, and its tests would
repeat that reading, mistakes included.

```text
You have not seen any implementation; work from this specification only.

{paste docs/spec.md}

Write pytest tests for {function} before it exists. Every expected value
must come from outside the code: a hand calculation (show the arithmetic
in a comment), a simulation with known parameters, or a known identity.
Never call {function} to obtain an expected value. Cover every case in
the Acceptance section: both signs of {signed parameter}, other units,
bad input, and one statistical check of the uncertainty. State the
reason for every tolerance.
```

Then:

1. Read every expected value and ask where the number comes from. Check
   the hand calculation yourself.
2. Run the tests against an empty function. Every test must fail (red).
   A test that passes now tests nothing.

Example answer: `answers/2b-tests.py` (now `tests/test_spectral_index.py`).

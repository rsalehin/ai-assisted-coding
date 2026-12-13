# Step 4: test the tests

Green tests are only worth something if they can fail.

1. Break the code on purpose: `python tools/break_the_code.py` flips the
   sign of alpha. At least one test must fail (here 5 of 8 do), while
   the tautological tests in `counterexamples/` still pass.
2. Read every expected value: "where does this number come from?" If the
   answer is "from the function under test", delete the test.
3. Tests are cheap now: add cases (both signs, units, bad input,
   statistics, properties that hold for any input).
4. Mutation testing (for example `mutmut`) automates step 1: it makes
   many small changes and lists the ones no test catches.

A prompt for a review in a fresh session:

```text
Here is a specification and a test file. For each test, state where its
expected value comes from (hand calculation, simulation with known input,
identity, or the function under test). List cases from the specification
that no test covers, and errors in the code that no test would catch,
such as a flipped sign or a missing constant factor.
```

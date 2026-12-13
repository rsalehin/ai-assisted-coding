# Step 3b: fix from the failure, never by changing the test

Paste the failing test and its output back into the same session.

```text
This test fails with your function:

{paste the test}

{paste the pytest output}

Change the function so that the test passes. Do not change the test,
and explain the change in one sentence.
```

Rerun all tests. Example answer: `answers/3b-corrected-answer.py`: the
error propagation now includes ln(10), and all 8 tests pass (green).

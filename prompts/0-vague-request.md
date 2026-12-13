# 0. The vague request (the starting point)

```text
Write a Python function that computes the spectral index of a radio
source from its flux densities at several frequencies.
```

A typical answer: `answers/0-vague-answer.py`. It runs, and it makes four
decisions the request did not make: the sign convention, the weights, the
units and whether an uncertainty is returned. Run on a simulated source
with alpha = -0.70 it reports +0.72 (notebook section 0).

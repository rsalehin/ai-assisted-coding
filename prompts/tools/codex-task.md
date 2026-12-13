# Codex: one task in the repository

Before the first task the repository needs `AGENTS.md` (conventions),
`docs/spec.md` (specification), tests with independent expected values,
and a separate branch with approval prompts on.

Demo: on branch `codex-demo` the body of `fit_spectral_index` is empty,
so the tests are red.

```text
Read AGENTS.md and docs/spec.md. Implement fit_spectral_index in
spectral/spectral_index.py. The tests in tests/ decide success; do not
edit them. Write a short plan first and stop for review.
```

After the task: `git diff tests/` is empty, `python -m pytest -q` passes
when you run it yourself, and `python tools/break_the_code.py` shows that
the tests can still fail.

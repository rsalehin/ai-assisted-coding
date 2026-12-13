# Step 1: ask for assumptions before any code

Send your rough request again, with an instruction not to write code yet.
The model's list shows which decisions the request leaves open, and so
what the specification (Step 2a) must answer.

```text
Here is my request:
{your request}

Do not write code yet. List every assumption you would have to make to
write this: conventions, units, the method, the outputs, what happens with
bad input. Mark each one as "stated in my request" or "your assumption".
```

Example answer: `answers/1-assumptions.md`. Read the list before any code
exists: every row marked "your assumption" is a decision you make in the
specification.

# Figures: specify a figure by its content

A request such as "plot the spectrum and the fit" leaves the axes, units
and the fit line to the model. Specify what the figure must show.

```text
Write a matplotlib script that plots {what} against {what}.
Axes: {linear | log-log}, because {reason}; labels with quantity and unit,
      e.g. "Flux density S (mJy)".
Data: {points} with {1-sigma error bars}.
Model: {fitted curve}, evaluated on a dense grid, not only at the data.
Also show: {e.g. the true input for simulated data; residuals data/fit}.
Legend: {e.g. the fitted value with its uncertainty}.
Output: a PNG at 150 dpi; no title (the caption goes in the document).
```

The test of a figure: plot data whose answer is known. For simulated data
the fit must lie on the true curve and a steep spectrum must fall from
left to right. Example answers: `answers/6-figure-vague.py` and
`answers/6-figure-specified.py`.

# SteppedIntRange
Add `click.types.SteppedIntRange(min=-5, max=11, *, step=5)` as an
opt-in Click parameter type. CLI input must parse as an integer, be between the
inclusive bounds, and satisfy `(value - min) % step == 0`. Reject off-grid
values even when they're in range. Anchoring at min must work for negative and
positive minima. Support other integer bounds and positive integer steps.
Reject non-integer configuration, inverted bounds, and nonpositive step with
ValueError. Invalid CLI inputs use normal Click BadParameter reporting.
Leave existing IntRange behavior unchanged.

Base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`. Return a candidate diff; run the upstream regression suite.

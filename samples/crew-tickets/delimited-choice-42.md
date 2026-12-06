# DelimitedChoice
Add `click.types.DelimitedChoice(choices, *, separator=';', max_items=5)`
as an opt-in Click parameter type. Parse a single option value into a tuple in
input order. Trim whitespace around each part. Choices are case-sensitive.
Reject empty tokens, unknown choices, duplicates, and lists longer than
`max_items` using Click's normal BadParameter reporting. Accept custom one-character
separators and positive integer limits; reject invalid configuration with ValueError.
Do not change existing parameter types. Example: `--colors 'red ; blue'`.

Base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`. Return a candidate diff; run the upstream regression suite.

# Resolve option provenance across a context chain
Add `click.core.find_parameter_source(ctx, name, *, inherit=False)` for diagnostics.
Return the current context's ParameterSource for the requested name. When
`inherit=True`, search ancestors only if the current context has no recorded
source for that name. The nearest recorded source wins, including DEFAULT;
don't infer from option values or mutate contexts. Return None if nowhere found.
For example, inspect where a root `--mode` value came from inside a subcommand.

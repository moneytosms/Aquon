# Explicit group aliases
Add `click.core.AliasedGroup(*args, aliases=None, **kwargs)`, a Group that
accepts explicit alias-to-command mappings (e.g. `{'ls': 'list'}`).
An exact registered command takes precedence. An alias never creates a second
help listing; the canonical help listing stays intact. Alias chains and missing
targets fail as unknown commands. Copy the mapping at construction so callers
cannot silently change a group later. Preserve standard Group behavior without aliases.

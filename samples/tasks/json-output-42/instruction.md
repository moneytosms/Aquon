# Structured command output
Add `click.utils.echo_json(value, *, file=None, err=False, indent=3)`. Output
one JSON document using Click's existing echo stream handling, with one trailing
newline. Default indentation is 3 spaces; `indent=None` is compact with
no added spaces. Preserve Unicode, keep the input object's key order, route
to stderr when err=True, and honor an explicit text stream. Serialization
errors must raise before writing. Leave click.echo unchanged.

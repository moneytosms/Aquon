"""Additional rule-driven Click feature families (prompts, references, tests)."""
from textwrap import dedent

def families(rng):
    indent = rng.choice([2, 3, 4])
    yield (
        "json-output", "src/click/utils.py",
        f"""# Structured command output
Add `click.utils.echo_json(value, *, file=None, err=False, indent={indent})`. Output
one JSON document using Click's existing echo stream handling, with one trailing
newline. Default indentation is {indent} spaces; `indent=None` is compact with
no added spaces. Preserve Unicode, keep the input object's key order, route
to stderr when err=True, and honor an explicit text stream. Serialization
errors must raise before writing. Leave click.echo unchanged.
""",
        dedent(f'''
        def echo_json(value, *, file=None, err=False, indent={indent}):
            import json

            separators = (",", ":") if indent is None else None
            rendered = json.dumps(value, ensure_ascii=False, indent=indent,
                                  separators=separators)
            echo(rendered, file=file, err=err)
        '''),
        dedent(f'''
        import io
        import click
        import pytest
        from click.testing import CliRunner

        def test_indentation_and_unicode():
            buf = io.StringIO()
            click.utils.echo_json({{"z": "café", "a": 4}}, file=buf)
            assert buf.getvalue() == '{{\\n{" " * indent}"z": "café",\\n{" " * indent}"a": 4\\n}}\\n'

        def test_compact_order():
            buf = io.StringIO()
            click.utils.echo_json({{"z": [1, 2], "a": True}}, file=buf, indent=None)
            assert buf.getvalue() == '{{"z":[1,2],"a":true}}\\n'

        def test_error_stream():
            @click.command()
            def cmd():
                click.utils.echo_json(["é"], err=True, indent=None)
            run = CliRunner().invoke(cmd)
            assert run.exit_code == 0, run.output
            assert run.stdout == ""
            assert run.stderr == '["é"]\\n'

        def test_serialization_failure_is_atomic():
            buf = io.StringIO()
            with pytest.raises(TypeError):
                click.utils.echo_json(object(), file=buf)
            assert buf.getvalue() == ""
        ''').replace('{"x": ""}.get("missing", ', '').replace("\\n'", "\\n'"),
        "ensure_ascii=False", "ensure_ascii=True",
    )
    alias = rng.choice(["ls", "show", "display"])
    yield (
        "explicit-command-aliases", "src/click/core.py",
        f"""# Explicit group aliases
Add `click.core.AliasedGroup(*args, aliases=None, **kwargs)`, a Group that
accepts explicit alias-to-command mappings (e.g. `{{{alias!r}: 'list'}}`).
An exact registered command takes precedence. An alias never creates a second
help listing; the canonical help listing stays intact. Alias chains and missing
targets fail as unknown commands. Copy the mapping at construction so callers
cannot silently change a group later. Preserve standard Group behavior without aliases.
""",
        dedent('''
        class AliasedGroup(Group):
            def __init__(self, *args, aliases=None, **kwargs):
                super().__init__(*args, **kwargs)
                self.aliases = dict(aliases or {})

            def get_command(self, ctx, cmd_name):
                direct = super().get_command(ctx, cmd_name)
                if direct is not None:
                    return direct
                target = self.aliases.get(cmd_name)
                if target is None:
                    return None
                return super().get_command(ctx, target)
        '''),
        dedent(f'''
        import click
        from click.testing import CliRunner

        def group(aliases=None):
            @click.group(cls=click.core.AliasedGroup, aliases=aliases)
            def app():
                pass
            @app.command("list")
            def show_list():
                """List entries."""
                click.echo("canonical")
            return app

        def test_explicit_alias_and_help():
            app = group({{{alias!r}: "list"}})
            runner = CliRunner()
            assert runner.invoke(app, [{alias!r}]).output == "canonical\\n"
            help_text = runner.invoke(app, ["--help"]).output
            assert "List entries." in help_text
            assert not any(line.strip().split()[:1] == [{alias!r}] for line in help_text.splitlines())

        def test_real_command_wins_collision():
            app = group({{{alias!r}: "list"}})
            @app.command({alias!r})
            def real():
                click.echo("real")
            assert CliRunner().invoke(app, [{alias!r}]).output == "real\\n"

        def test_missing_and_chained_aliases():
            app = group({{{alias!r}: "list", "chain": {alias!r}, "bad": "missing"}})
            for name in ("chain", "bad"):
                result = CliRunner().invoke(app, [name])
                assert result.exit_code == 2 and "No such command" in result.output

        def test_aliases_are_copied():
            aliases = {{{alias!r}: "list"}}
            app = group(aliases)
            aliases.clear()
            assert CliRunner().invoke(app, [{alias!r}]).exit_code == 0
        '''),
        "if direct is not None:", "if direct is not None and cmd_name not in self.aliases:",
    )
    flag = rng.choice(["mode", "profile", "flavor"])
    yield (
        "context-parameter-provenance", "src/click/core.py",
        f"""# Resolve option provenance across a context chain
Add `click.core.find_parameter_source(ctx, name, *, inherit=False)` for diagnostics.
Return the current context's ParameterSource for the requested name. When
`inherit=True`, search ancestors only if the current context has no recorded
source for that name. The nearest recorded source wins, including DEFAULT;
don't infer from option values or mutate contexts. Return None if nowhere found.
For example, inspect where a root `--{flag}` value came from inside a subcommand.
""",
        dedent('''
        def find_parameter_source(ctx, name, *, inherit=False):
            current = ctx
            while current is not None:
                source = current.get_parameter_source(name)
                if source is not None or not inherit:
                    return source
                current = current.parent
            return None
        '''),
        dedent(f'''
        import click
        from click.core import ParameterSource
        from click.testing import CliRunner

        def test_nested_command_source():
            @click.group()
            @click.option("--{flag}", default="safe")
            def root(**kwargs):
                pass
            @root.command()
            @click.pass_context
            def child(ctx):
                lookup = click.core.find_parameter_source
                assert lookup(ctx, {flag!r}) is None
                click.echo(lookup(ctx, {flag!r}, inherit=True).name)
            runner = CliRunner()
            assert runner.invoke(root, ["--{flag}", "strict", "child"]).output == "COMMANDLINE\\n"
            assert runner.invoke(root, ["child"]).output == "DEFAULT\\n"

        def test_nearest_default_shadows_grandparent():
            root = click.Context(click.Command("root"))
            mid = click.Context(click.Command("mid"), parent=root)
            leaf = click.Context(click.Command("leaf"), parent=mid)
            root.set_parameter_source({flag!r}, ParameterSource.COMMANDLINE)
            mid.set_parameter_source({flag!r}, ParameterSource.DEFAULT)
            look = click.core.find_parameter_source
            assert look(leaf, {flag!r}, inherit=True) is ParameterSource.DEFAULT
            assert look(leaf, {flag!r}) is None
            assert look(leaf, "missing", inherit=True) is None
            assert look(root, {flag!r}) is ParameterSource.COMMANDLINE
        '''),
        "if source is not None or not inherit:", "if (source is not None and source != ParameterSource.DEFAULT) or not inherit:",
    )

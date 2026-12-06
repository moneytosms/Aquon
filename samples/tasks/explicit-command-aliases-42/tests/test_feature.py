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
    app = group({'ls': "list"})
    runner = CliRunner()
    assert runner.invoke(app, ['ls']).output == "canonical\n"
    help_text = runner.invoke(app, ["--help"]).output
    assert "List entries." in help_text
    assert not any(line.strip().split()[:1] == ['ls'] for line in help_text.splitlines())

def test_real_command_wins_collision():
    app = group({'ls': "list"})
    @app.command('ls')
    def real():
        click.echo("real")
    assert CliRunner().invoke(app, ['ls']).output == "real\n"

def test_missing_and_chained_aliases():
    app = group({'ls': "list", "chain": 'ls', "bad": "missing"})
    for name in ("chain", "bad"):
        result = CliRunner().invoke(app, [name])
        assert result.exit_code == 2 and "No such command" in result.output

def test_aliases_are_copied():
    aliases = {'ls': "list"}
    app = group(aliases)
    aliases.clear()
    assert CliRunner().invoke(app, ['ls']).exit_code == 0

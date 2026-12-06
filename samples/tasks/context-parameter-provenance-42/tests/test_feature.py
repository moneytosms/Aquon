import click
from click.core import ParameterSource
from click.testing import CliRunner

def test_nested_command_source():
    @click.group()
    @click.option("--mode", default="safe")
    def root(**kwargs):
        pass
    @root.command()
    @click.pass_context
    def child(ctx):
        lookup = click.core.find_parameter_source
        assert lookup(ctx, 'mode') is None
        click.echo(lookup(ctx, 'mode', inherit=True).name)
    runner = CliRunner()
    assert runner.invoke(root, ["--mode", "strict", "child"]).output == "COMMANDLINE\n"
    assert runner.invoke(root, ["child"]).output == "DEFAULT\n"

def test_nearest_default_shadows_grandparent():
    root = click.Context(click.Command("root"))
    mid = click.Context(click.Command("mid"), parent=root)
    leaf = click.Context(click.Command("leaf"), parent=mid)
    root.set_parameter_source('mode', ParameterSource.COMMANDLINE)
    mid.set_parameter_source('mode', ParameterSource.DEFAULT)
    look = click.core.find_parameter_source
    assert look(leaf, 'mode', inherit=True) is ParameterSource.DEFAULT
    assert look(leaf, 'mode') is None
    assert look(leaf, "missing", inherit=True) is None
    assert look(root, 'mode') is ParameterSource.COMMANDLINE

import click
import pytest
from click.testing import CliRunner

def invoke(value, **kwargs):
    t = click.types.DelimitedChoice(["red", "blue", "green", "gold", "ivory", "pink"], **kwargs)
    @click.command()
    @click.option("--colors", type=t, required=True)
    def cmd(colors):
        click.echo(repr(colors))
    return CliRunner().invoke(cmd, ["--colors", value])

@pytest.mark.parametrize(("text", "result"), [
    ("red ; blue", "('red', 'blue')"),
    ("green;red", "('green', 'red')"),
    ("gold", "('gold',)"),
])
def test_valid(text, result):
    r = invoke(text)
    assert r.exit_code == 0, r.output
    assert r.output.strip() == result

@pytest.mark.parametrize("text", [
    "red;;blue", "yellow", "RED", "red;red",
    'red;blue;green;gold;ivory;pink',
])
def test_rejects(text):
    r = invoke(text)
    assert r.exit_code == 2 and "Invalid value" in r.output, r.output

def test_configuration():
    assert invoke("red/blue", separator="/", max_items=2).exit_code == 0
    assert invoke("red/blue", separator="/", max_items=1).exit_code == 2
    with pytest.raises(ValueError):
        click.types.DelimitedChoice(["red"], separator="")
    with pytest.raises(ValueError):
        click.types.DelimitedChoice(["red"], max_items=0)

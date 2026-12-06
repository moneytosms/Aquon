import click
import pytest
from click.testing import CliRunner

def invoke(value, **kwargs):
    t = click.types.SteppedIntRange(**kwargs)
    @click.command()
    @click.option("--count", type=t, required=True)
    def cmd(count):
        click.echo(str(count))
    return CliRunner().invoke(cmd, [f"--count={value}"])

@pytest.mark.parametrize("value", [-5, 0, 10])
def test_valid(value):
    r = invoke(value)
    assert r.exit_code == 0 and r.output.strip() == str(value), r.output

@pytest.mark.parametrize("value", [-6, -4, 11, 12, "not-a-number"])
def test_rejects(value):
    r = invoke(value)
    assert r.exit_code == 2 and "Invalid value" in r.output, r.output

def test_custom_and_legacy():
    assert invoke(7, min=5, max=9, step=2).exit_code == 0
    assert invoke(6, min=5, max=9, step=2).exit_code == 2
    assert click.IntRange(0, 3).convert("2", None, None) == 2

@pytest.mark.parametrize("kwargs", [{"step": 0}, {"step": True}, {"min": 9, "max": 0}])
def test_bad_configuration(kwargs):
    with pytest.raises(ValueError):
        click.types.SteppedIntRange(**kwargs)

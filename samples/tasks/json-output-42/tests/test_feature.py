import io
import click
import pytest
from click.testing import CliRunner

def test_indentation_and_unicode():
    buf = io.StringIO()
    click.utils.echo_json({"z": "café", "a": 4}, file=buf)
    assert buf.getvalue() == '{\n   "z": "café",\n   "a": 4\n}\n'

def test_compact_order():
    buf = io.StringIO()
    click.utils.echo_json({"z": [1, 2], "a": True}, file=buf, indent=None)
    assert buf.getvalue() == '{"z":[1,2],"a":true}\n'

def test_error_stream():
    @click.command()
    def cmd():
        click.utils.echo_json(["é"], err=True, indent=None)
    run = CliRunner().invoke(cmd)
    assert run.exit_code == 0, run.output
    assert run.stdout == ""
    assert run.stderr == '["é"]\n'

def test_serialization_failure_is_atomic():
    buf = io.StringIO()
    with pytest.raises(TypeError):
        click.utils.echo_json(object(), file=buf)
    assert buf.getvalue() == ""

"""Tests for the C-version fallback (issue #10).

Each scenario runs in a fresh Python process, because the decision "is libyaml available?" is
made when yaml and yamlloader are imported. ``sys.modules["yaml._yaml"] = None`` makes
``import yaml._yaml`` fail, which is exactly what PyYAML sees when it was built without libyaml.
"""

import subprocess
import sys
import textwrap

import pytest
import yaml

HIDE_LIBYAML = 'import sys; sys.modules["yaml._yaml"] = None\n'


def run_python(code, hide_libyaml=False):
    code = textwrap.dedent(code)
    if hide_libyaml:
        code = HIDE_LIBYAML + code
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr


def test_no_libyaml_default_falls_back():
    run_python(hide_libyaml=True, code="""
        import yaml
        import yamlloader
        from collections import OrderedDict
        assert not yaml.__with_libyaml__
        data = yaml.load("b: 1\\na: 2", Loader=yamlloader.ordereddict.CLoader)
        assert isinstance(data, OrderedDict) and list(data) == ["b", "a"]
        out = yaml.dump(data, Dumper=yamlloader.ordereddict.CDumper)
        assert out == "b: 1\\na: 2\\n"
        # yamlloader must not monkey-patch PyYAML itself
        assert not hasattr(yaml, "CLoader") and not hasattr(yaml, "CSafeLoader")
    """)


def test_no_libyaml_fallback_disabled_does_not_break_import():
    run_python(hide_libyaml=True, code="""
        import yaml
        import yamlloader
        yamlloader.settings.ALLOW_NON_C_FALLBACK = False
        # the pure-Python classes keep working
        assert yaml.load("a: 1", Loader=yamlloader.ordereddict.SafeLoader) == {"a": 1}
        for name in ["CLoader", "CSafeLoader"]:
            try:
                yaml.load("a: 1", Loader=getattr(yamlloader.ordereddict, name))
            except RuntimeError as err:
                assert "ALLOW_NON_C_FALLBACK" in str(err)
            else:
                raise AssertionError(f"{name} should raise")
        for name in ["CDumper", "CSafeDumper"]:
            try:
                yaml.dump({"a": 1}, Dumper=getattr(yamlloader.ordereddict, name))
            except RuntimeError:
                pass
            else:
                raise AssertionError(f"{name} should raise")
    """)


@pytest.mark.skipif(not yaml.__with_libyaml__, reason="PyYAML built without libyaml")
def test_with_libyaml_uses_c_version():
    run_python("""
        import yaml
        import yamlloader
        yamlloader.settings.ALLOW_NON_C_FALLBACK = False
        od = yamlloader.ordereddict
        assert issubclass(od.CLoader, yaml.CLoader)
        assert issubclass(od.CSafeLoader, yaml.CSafeLoader)
        assert issubclass(od.CDumper, yaml.CDumper)
        assert issubclass(od.CSafeDumper, yaml.CSafeDumper)
        assert yaml.load("a: 1", Loader=od.CLoader) == {"a": 1}
    """)
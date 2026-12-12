import sys
from io import StringIO

import pytest
from bs4 import BeautifulSoup
from sphinx.application import Sphinx


@pytest.mark.skipif(sys.version_info < (3, 12), reason="Requires PEP 695 syntax")
def test_generic_type_alias_preserves_its_type_parameter(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "aliases.py").write_text(
        'type GenericAlias[T: str] = tuple[T, T]\n"""A generic alias."""\n',
        encoding="utf8",
    )
    (tmp_path / "conf.py").write_text(
        "extensions = ['autoapi.extension']\nautoapi_dirs = ['source']\n",
        encoding="utf8",
    )
    (tmp_path / "index.rst").write_text(
        "Title\n=====\n\n.. toctree::\n\n   autoapi/index\n", encoding="utf8"
    )
    warnings = StringIO()
    app = Sphinx(
        srcdir=tmp_path,
        confdir=tmp_path,
        outdir=tmp_path / "_build",
        doctreedir=tmp_path / "_doctrees",
        buildername="html",
        warning=warnings,
        warningiserror=True,
        confoverrides={
            "suppress_warnings": ["app.add_node", "app.add_directive", "app.add_role"]
        },
    )
    app.build()
    assert app.statuscode == 0, warnings.getvalue()
    html = (tmp_path / "_build" / "autoapi" / "aliases" / "index.html").read_text(
        encoding="utf8"
    )
    signature = BeautifulSoup(html, features="html.parser").find(
        id="aliases.GenericAlias"
    )
    assert signature
    assert [p.get_text() for p in signature.find_all(class_="sig-param")] == ["T: str"]
    assert "tuple[T, T]" in signature.get_text()

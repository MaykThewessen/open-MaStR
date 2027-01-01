import csv

import pytest

from open_mastr.soap_api.metadata.create import column_docs_csv
from open_mastr.utils.docs import generate_data_docs


def test_column_docs_preserve_order_and_missing_examples(tmp_path):
    names = column_docs_csv(["solar", "wind"], tmp_path)
    assert names == ["bnetza_open_mastr_solar.csv", "bnetza_open_mastr_wind.csv"]
    with (tmp_path / names[0]).open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream)
        assert rows.fieldnames == ["Column", "Description", "Type", "Example"]
        first = next(rows)
        assert first["Column"] == "EinheitMastrNummer"
        assert first["Description"]
        assert first["Example"] == ""


def test_unknown_technology_leaves_no_partial_output(tmp_path):
    with pytest.raises(KeyError, match="unknown"):
        column_docs_csv(["solar", "unknown"], tmp_path)
    assert not list(tmp_path.iterdir())


def test_generate_data_docs_links_each_technology(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    generate_data_docs()
    output = tmp_path / "_data"
    document = (output / "raw_data.rst").read_text(encoding="utf-8")
    assert "deprecated" in document
    tables = list((output / "raw").glob("*.csv"))
    assert len(tables) == 8
    for table in tables:
        assert f":file: raw/{table.name}" in document

import importlib.util
import json
from importlib.resources import files
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("build_data", Path(__file__).parents[1] / "tools/build_data.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def test_entire_release_dataset_is_screened():
    names = json.loads(files("faker_pet_names").joinpath("data/names.json").read_text())
    for group in names.values():
        for name in group:
            assert builder.normalize(name) == name
            assert builder.screened(name), "Release data failed content screening"


def test_normalization():
    assert builder.normalize("  Zoe\u0308  ") == "Zoë"
    assert builder.normalize("  Mr.  O’Malley ") == "Mr. O’Malley"
    for value in ["unknown", "N/A", "", "1234", "\x00Milo", "a" * 81]:
        assert builder.normalize(value) is None


def test_build_accounting_and_order(monkeypatch):
    monkeypatch.setattr(builder, "screened", lambda n: n != "Excluded")
    rows = [
        {"species": "Dog", "animal_s_name": n, "frequency": str(c)}
        for n, c in [("Milo", 3), ("milo", 2), (" MILO ", 1), ("unknown", 2), ("Excluded", 4)]
    ]
    encoded, stats = builder.build(json.dumps(rows).encode())
    assert json.loads(encoded)["dog"] == {"Milo": 6}
    assert stats["excluded"] == {"invalid_observations": 2, "screened_groups": 1, "screened_observations": 4}
    reversed_bytes, _ = builder.build(json.dumps(list(reversed(rows))).encode())
    assert encoded == reversed_bytes


@pytest.mark.parametrize("species, frequency", [("Bird", "1"), ("Dog", "0")])
def test_invalid_source(species, frequency):
    with pytest.raises(ValueError):
        builder.build(json.dumps([{"species": species, "animal_s_name": "Milo", "frequency": frequency}]).encode())

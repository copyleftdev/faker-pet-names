import hashlib
import json
import random
from collections import OrderedDict
from importlib.resources import files

import pytest
from faker import Faker

from faker_pet_names import Provider


def make_fake(seed=8128, weighted=True):
    instance = Faker("en_US", includes=["faker_pet_names"], use_weighting=weighted)
    instance.seed_instance(seed)
    return instance


def dataset():
    return json.loads(files("faker_pet_names").joinpath("data/names.json").read_text(encoding="utf-8"))


def test_source_accounting_and_integrity():
    raw = files("faker_pet_names").joinpath("data/names.json").read_bytes()
    stats = json.loads(files("faker_pet_names").joinpath("data/statistics.json").read_text())
    assert hashlib.sha256(raw).hexdigest() == stats["names_sha256"]
    names = json.loads(raw)
    assert set(names) == {"dog", "cat"}
    assert {s: len(v) for s, v in names.items()} == stats["retained_names"]
    assert sum(sum(v.values()) for v in names.values()) == stats["retained_observations"]
    assert stats["source_observations"] == (
        stats["retained_observations"]
        + stats["excluded"]["invalid_observations"]
        + stats["excluded"]["screened_observations"]
    )
    for group in names.values():
        assert len(group) > 5000
        assert list(group) == sorted(group, key=lambda n: (n.casefold(), n))
        assert len(group) == len({n.casefold() for n in group})
        assert all(type(count) is int and count > 0 for count in group.values())


def test_seed_replay_and_independent_instances():
    first, second, different = make_fake(), make_fake(), make_fake(999)
    expected = [first.cat_name() for _ in range(100)]
    random.seed(123)
    Faker.seed(456)
    assert expected == [second.cat_name() for _ in range(100)]
    assert expected != [different.cat_name() for _ in range(100)]


def test_state_replay():
    fake = make_fake()
    state = fake.random.getstate()
    expected = [fake.pet_name() for _ in range(25)]
    fake.random.setstate(state)
    assert expected == [fake.pet_name() for _ in range(25)]


@pytest.mark.parametrize("species", ["dog", "cat"])
def test_membership_and_unique(species):
    fake = make_fake()
    names = dataset()[species]
    assert all(fake.pet_name(species) in names for _ in range(500))
    assert len({fake.unique.pet_name(species) for _ in range(100)}) == 100


def test_aliases():
    assert make_fake().dog_name() == make_fake().pet_name("DOG")
    assert make_fake().cat_name() == make_fake().pet_name("CAT")


@pytest.mark.parametrize("species", ["", "bird", "dogs", None, 1, []])
def test_unsupported_species(species):
    with pytest.raises(ValueError, match="species must"):
        make_fake().pet_name(species)


@pytest.mark.parametrize("weighted, low, high", [(True, 0.85, 0.95), (False, 0.45, 0.55)])
def test_weighting(weighted, low, high):
    fake = make_fake(weighted=weighted)
    provider = next(p for p in fake.get_providers() if isinstance(p, Provider))
    provider._names["dog"] = OrderedDict([("Common", 9), ("Rare", 1)])
    ratio = sum(fake.pet_name() == "Common" for _ in range(4000)) / 4000
    assert low < ratio < high


def test_manual_registration():
    fake = Faker("en_US")
    fake.add_provider(Provider)
    fake.seed_instance(123)
    assert fake.pet_name("cat") in dataset()["cat"]

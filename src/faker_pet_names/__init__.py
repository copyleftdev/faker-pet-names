"""Seattle-derived pet names for Faker; see README.md for provenance and limits."""

import json
from collections import OrderedDict
from pathlib import Path

from faker.generator import Generator
from faker.providers import BaseProvider


class Provider(BaseProvider):
    """Species-specific names; honors Faker seeding and use_weighting."""

    # City of Seattle public-domain pet-license aggregate, retrieved 2026-12-02.
    # Alphabetical data and integer frequency weights are pinned on disk.
    def __init__(self, generator: Generator) -> None:
        super().__init__(generator)
        data = json.loads((Path(__file__).parent / "data/names.json").read_text(encoding="utf-8"))
        self._names = {species: OrderedDict(names) for species, names in data.items()}

    def pet_name(self, species: str = "dog") -> str:
        """Return a dog or cat name; unsupported species fail explicitly."""
        if not isinstance(species, str) or species.casefold() not in self._names:
            raise ValueError("species must be dog or cat")
        return self.random_element(self._names[species.casefold()])

    def dog_name(self) -> str:
        return self.pet_name("dog")

    def cat_name(self) -> str:
        return self.pet_name("cat")

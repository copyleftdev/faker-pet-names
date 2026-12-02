# faker-pet-names

A standalone [Faker](https://faker.readthedocs.io/) community provider for dog and
cat names, derived from a screened public-domain City of Seattle dataset.

## Install and use

```sh
python -m pip install faker-pet-names
```

```python
from faker import Faker

fake = Faker("en_US", includes=["faker_pet_names"], use_weighting=True)
fake.seed_instance(12012027)

fake.pet_name("dog")
fake.pet_name("cat")
fake.dog_name()
fake.cat_name()
```

`species` accepts `dog` or `cat`, case-insensitively, and defaults to `dog`.
Unsupported species raise `ValueError`. Use `includes` so Faker applies its
weighting configuration when loading the provider. Set `use_weighting=False`
for equal probability per retained name; otherwise source frequency supplies the
weights. `add_provider(Provider)` also works, but uses BaseProvider's default
weighting behavior rather than the Faker factory's requested weighting setting.

Names can repeat. Names are not identifiers. Faker's `unique` wrapper is available,
but the pool is finite and may exhaust. Seed, Faker version, dataset version and
call order must match to reproduce a sequence. Faker is pinned for this release.

## Data and scope

The source is Seattle's public-domain pet-license dataset, retrieved 2026-12-02.
Only name/species frequency aggregates were fetched, covering 38,379 observations.
No license IDs, ZIP codes, owner names or relationships were collected. Counts and
hashes of the screened release are included in `data/statistics.json`.

Unicode normalization, placeholder rejection, case-insensitive consolidation and
English content screening run at build-data time. The runtime package contains
only screened names and metadata, with no network access or telemetry. The original
unscreened aggregate and the filter's word list are not distributed.

Frequencies describe licensed Seattle pets at that snapshot, not global naming
preferences. Changing Faker's locale does not change this dataset. English
screening is conservative, excludes ambiguous matches and is not a multilingual
safety guarantee. Treat generated names as ordinary untrusted text when rendering.
See [data policy](docs/data-policy.md) and [NOTICE](NOTICE) for attribution.

## Development

```sh
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m coverage run -m pytest
.venv/bin/python -m coverage report
.venv/bin/python -m black --check src tests tools
.venv/bin/python -m build
.venv/bin/python -m twine check --strict dist/*
```

Tests cover seeded replay, instance isolation, species membership, weighting,
invalid arguments, normalization, frequency accounting and release-data screening.
CI tests the built wheel on Python 3.10–3.14. See [release checklist](docs/releasing.md).

Code: MIT. Source data: public domain, City of Seattle. This project is independent
of and not endorsed by Faker or the City of Seattle.

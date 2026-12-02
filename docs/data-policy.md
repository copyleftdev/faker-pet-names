# Data provenance and screening

Source: [Seattle Pet Licenses, jguv-t9rb](https://data.seattle.gov/City-Administration/Seattle-Pet-Licenses/jguv-t9rb).
The metadata API designates the dataset PUBLIC_DOMAIN. Retrieval date: 2026-12-02.
Exact query, source update epoch and retained fields are in package `data/provenance.json`.

The query selects only species, animal name and count, grouping dog/cat records.
Its limit is 50,000 groups; the retrieved snapshot has 14,433 groups. The raw
aggregate hash is retained; the unscreened input itself is not redistributed.

`tools/build_data.py` applies the following deterministic policy:

1. Reject controls, blank/numeric-only labels, missing-value placeholders and
   names longer than 80 characters; normalize NFC and collapse whitespace.
2. Consolidate case-insensitive names by species, summing frequencies.
3. Screen every spelling and its accent-folded equivalent with the default
   English list in `better-profanity==0.7.0`. Exclude the whole group if flagged.
4. Keep the most frequent spelling, with a lexical tie-break; sort alphabetically.
5. Store only approved labels, counts, summary totals and hashes. Rejected strings
   and the screening library's word list are not included in code or documentation.

Conservative matches may exclude harmless pet names. No exceptions are applied.
This policy is an English-language screen, not a universal linguistic classifier.
The dependency is development-only and is not imported by the provider at runtime.

For a refresh, explicitly download the documented aggregate query to a local file,
verify licensing and query completeness, then run:

```sh
python tools/build_data.py /path/to/aggregate.json
python tools/build_data.py /path/to/aggregate.json --check
```

Review statistics, membership, hashes and tests before releasing a new dataset
version. Re-fetching the live source may differ from the initial snapshot; never
silently replace source hashes or claim identical seeded results across changes.

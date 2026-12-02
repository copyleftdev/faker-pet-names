# Release checklist

1. Run tests, provider branch coverage, formatting, wheel/sdist builds and strict
   Twine metadata validation. Install the wheel in a clean environment and run tests.
2. Verify the package includes the screened dataset, LICENSE and NOTICE, and excludes
   source aggregates, credentials, caches, filter word lists and development environments.
3. Commit the reviewed sources; tag the exact release commit.
4. Publish the checked artifacts to PyPI. Use a scoped API token outside the repository
   or the manually dispatched `publish.yml` workflow with a configured PyPI trusted publisher.
5. Download the published version in a fresh environment and verify usage and package tests.
6. Only then submit the community-provider listing change to joke2k/faker. Its requirements
   include tests, PyPI publication, OSI-approved licensing, no duplicate built-in functionality,
   no profanity, and no malicious or telemetry code.

Trusted publisher values: project `faker-pet-names`, owner `copyleftdev`, repository
`faker-pet-names`, workflow `publish.yml`, environment `pypi`. The workflow publishes
only a matching `v` version tag. No credentials belong in repository files or PR text.

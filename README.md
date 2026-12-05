# ci-publish-doxygen

Reusable GitHub Actions workflow for building and publishing versioned
Doxygen documentation.

The workflow:
 - builds documentation for pull requests without publishing them;
 - build and publishes documentation on commits to `develop`; and
 - builds and publishes version-numbered release documentation for published (tagged) releases.

Documentation labeled as `latest` is built from `develop`, and links to
versioned documentation by automatically searching the repo's `gh-pages` branch
for directories with the name `ver-x.y.z`.

Each caller provides its own `push`, `pull_request`, `release`, and
`workflow_dispatch` triggers and grants `contents: write`, `pages: write`, and
`id-token: write`. The caller must serialize publication runs, as in:

```yaml
name: docs

on:
  push:
  pull_request:
  release:
    types: [published]
  workflow_dispatch:

concurrency:
  group: docs-${{ (github.event_name == 'workflow_dispatch' || github.event_name == 'release' || github.ref == 'refs/heads/develop') && 'publish' || github.ref }}
  queue: max

permissions:
  contents: write
  pages: write
  id-token: write

jobs:
  docs:
    uses: NOAA-EMC/ci-publish-doxygen/.github/workflows/docs.yml@main
```

The caller repository must have a `develop` branch, a `gh-pages` branch, a
`github-pages` environment, and GitHub Pages configured for GitHub Actions.
Its `docs` directory must support the standalone CMake `doc` target and generate
HTML in `build/docs/html`. Release tags must identify revisions that support the
same standalone documentation build and be valid PEP 440 versions, optionally
prefixed with `v`.

This code is developed with the help of GenAI tools. All repo content has been
reviewed by NOAA personnel.

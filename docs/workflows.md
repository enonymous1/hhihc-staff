# Workflows and actions used

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` (CI) | Push to `main`, pull requests | Ruff lint + format check, pytest on Python 3.11/3.12, freeze smoke build |
| `pages.yml` (Deploy concept demo to GitHub Pages) | Push to `main`, manual dispatch | Split jobs: **validate** (ruff + pytest) -> **build** (freeze + upload Pages artifact) -> **deploy** (publish). Upload and deploy are never in the same job. |

## Actions used

| Action | Vendor / link | Typical usage |
|---|---|---|
| `actions/checkout@v7` | GitHub — https://github.com/actions/checkout | Check out the repository on the runner |
| `actions/setup-python@v7` | GitHub — https://github.com/actions/setup-python | Install the requested Python version |
| `actions/configure-pages@v6` | GitHub — https://github.com/actions/configure-pages | Configure GitHub Pages for the build |
| `actions/upload-pages-artifact@v5` | GitHub — https://github.com/actions/upload-pages-artifact | Upload the frozen site as the `github-pages` artifact |
| `actions/deploy-pages@v5` | GitHub — https://github.com/actions/deploy-pages | Deploy the uploaded artifact to GitHub Pages |

Versions match the known-good pins already used in the
`hhihc-redesign` and `workspace-monitor` repositories.

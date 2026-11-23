<p align="center">
  <img src="https://raw.githubusercontent.com/opentidehq/.github/main/assets/svg/logo-normal.svg" alt="opentide" width="280">
</p>

<p align="center">
  <strong>Open Threat-Informed Detection Engineering</strong>
</p>

opentide is spec-driven development for agentic detection engineering. An ontology and a taxonomy tie every detection to the threat it covers, so rules stay aligned as people and agents write them. opentide validates, generates, deploys and documents them across security operations platforms.

```bash
pip install opentide==0.1.0
opentide setup
opentide validate --strict
```

Docs, blog, and specs: **[opentide.org](https://opentide.org)**

| Repo | Role |
|------|------|
| [opentide](https://github.com/opentidehq/opentide) | Engine — CLI, MCP, SDK (PyPI) |
| [specifications](https://github.com/opentidehq/specifications) | Normative object specs and vocabularies |
| [library](https://github.com/opentidehq/library) | Public registry of published detection objects |
| [explorer](https://github.com/opentidehq/explorer) | Deployable app to explore objects end to end |
| [skills](https://github.com/opentidehq/skills) | Canonical agent skills for detection engineering |
| [website](https://github.com/opentidehq/website) | Site and docs ([opentide.org](https://opentide.org)) |

`opentide setup` scaffolds a detection repository, CI (GitHub, GitLab, Azure DevOps), MCP, and skills. You do not start from an InitTide template.

If you still have a pinned CoreTide submodule, it keeps resolving. New work goes on the package — first public release **0.1.0**. Notes: [opentide.org/docs/usage/releases/](https://opentide.org/docs/usage/releases/). Migration: [opentide.org/docs/usage/migration/](https://opentide.org/docs/usage/migration/).

Brand assets (logo, icon, badges): [`assets/`](assets/).

All opentide projects are licensed under the [European Union Public Licence (EUPL) 1.2](https://eupl.eu/1.2/en/).

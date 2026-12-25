[![opentide: Catch the threats in a sea of events.](https://raw.githubusercontent.com/opentidehq/.github/main/assets/readme/profile.svg)](https://opentide.org)

**Agentic detection engineering at machine speed, open source.** Your coding agent writes and checks the rules, you approve the merge, and your pipeline deploys them.

[opentide.org](https://opentide.org) · [Quickstart](https://opentide.org/docs/usage/quickstart/) · [Docs](https://opentide.org/docs/usage/) · [Specifications](https://opentide.org/docs/specifications/) · [Blog](https://opentide.org/blog/) · [Changelog](https://opentide.org/changelog/)

```bash
pip install opentide
opentide setup          # a detection repository: your platforms, CI, editor and agent
opentide validate       # check every object and every query, offline
```

![opentide validate --strict finds a type error in a KQL query, at its line and column. Once the rule is fixed, the same command passes.](https://raw.githubusercontent.com/opentidehq/.github/main/assets/readme/terminal.svg)

## The repositories

| Repository | What it is |
| --- | --- |
| [opentide](https://github.com/opentidehq/opentide) | The CLI, the MCP server, the language server and the SDKs |
| [specifications](https://github.com/opentidehq/specifications) | What a threat, an objective, a rule and each platform's block mean |
| [library](https://github.com/opentidehq/library) | Threats, objectives and rules anyone can reuse |
| [explorer](https://github.com/opentidehq/explorer) | An app to read a detection library and see its gaps |
| [vscode-extension](https://github.com/opentidehq/vscode-extension) | The workbench for VS Code, Cursor and other editors |
| [skills](https://github.com/opentidehq/skills) | What a coding agent should know before it writes a detection |
| [website](https://github.com/opentidehq/website) | [opentide.org](https://opentide.org): the docs, the blog and the changelog |

## Start from the threat

![Three files. The threat Poisoned npm package in CI, the objective Stolen CI key in use, which names the threat, and the rule CI key used outside CI, which names the objective and holds a query for Sentinel and one for Splunk.](https://raw.githubusercontent.com/opentidehq/.github/main/assets/readme/chain.svg)

A rule names its objective, and an objective names its threats. You can always say why a rule exists, and which threats have none. The [public library](https://opentidehq.github.io/library/) shows it at work.

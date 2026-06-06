# changeloom

[![CI](https://github.com/adaada221/changeloom/actions/workflows/ci.yml/badge.svg)](https://github.com/adaada221/changeloom/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

**Turn your git history into clean, grouped release notes — in one command.**

`changeloom` reads a range of commits, parses the [Conventional Commits](https://www.conventionalcommits.org/) grammar (`type(scope)!: summary`), buckets everything into ordered sections (Features, Bug Fixes, Performance, …), surfaces breaking changes up top, and renders tidy Keep-a-Changelog-style markdown. Parsing and grouping are fully deterministic; an optional small LLM adds a one-line human summary at the top.

## Highlights

- **Deterministic by default** — the changelog is built from a typed parser, not a model. Same commits in, same notes out. No API key needed.
- **Breaking changes first** — both `feat!:` and `BREAKING CHANGE:` footers are detected and pulled into their own section.
- **Nothing dropped** — non-conventional commits land in an "Other Changes" bucket instead of vanishing.
- **Optional LLM polish** — `--summary` asks any OpenAI-compatible *small* model (`gpt-4o-mini`, a local 7B via vLLM/llama.cpp, etc.) for a single friendly sentence. It only summarizes; it never invents entries.

## Install

```bash
git clone https://github.com/adaada221/changeloom.git
cd changeloom
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

Generate notes for everything since the last tag:

```bash
changeloom generate v1.0.0..HEAD --version 1.1.0
```

```markdown
## 1.1.0

### Features

- **ui:** dark mode (aaa1111)
- export to CSV (bbb2222)

### Bug Fixes

- **api:** null pointer on login (ccc3333)

### Documentation

- update README (ddd4444)
```

Write straight to a file:

```bash
changeloom generate v1.0.0..HEAD --version 1.1.0 -o CHANGELOG-1.1.0.md
```

### Optional one-line summary

```bash
export CHANGELOOM_BASE_URL="https://api.openai.com/v1"   # or a local server
export CHANGELOOM_MODEL="gpt-4o-mini"                    # any small model works
export CHANGELOOM_API_KEY=***

changeloom generate v1.0.0..HEAD --version 1.1.0 --summary
```

```markdown
## 1.1.0

> This release introduces dark mode and CSV export, plus a login crash fix.

### Features
...
```

If the model is unreachable, the summary is skipped and the deterministic changelog is still produced.

## Configuration

| Env var | Default | Purpose |
| --- | --- | --- |
| `CHANGELOOM_BASE_URL` | `https://api.openai.com/v1` | OpenAI-compatible endpoint |
| `CHANGELOOM_MODEL` | `gpt-4o-mini` | Model used for `--summary` |
| `CHANGELOOM_API_KEY` | `EMPTY` | API key (local servers ignore it) |

## Roadmap

- [ ] Auto-detect the latest tag so `--version` can be inferred
- [ ] `--format json` output for piping into other tooling
- [ ] Per-section LLM rewrites (not just the top summary)
- [ ] GitHub Action wrapper for release automation
- [ ] Commit-author grouping and contributor credits

## License

MIT — see [LICENSE](LICENSE).

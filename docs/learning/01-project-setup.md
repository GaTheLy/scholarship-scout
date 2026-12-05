# 01: Project setup (uv, ruff, pytest, src layout)

Piece 1, built 5 Dec 2026. Files: `pyproject.toml`, `uv.lock`, `.python-version`,
`src/scout/__init__.py`, `tests/test_setup.py`.

## In my own words

> Per CLAUDE.md, this section is Abel's to write. A few sentences per prompt is enough.
> Write it after the homework; it will be easier.

- What is the setup for, in one or two sentences?
- `pyproject.toml` vs `uv.lock`: what does each record, and what goes wrong without the lockfile?
- Why the src layout? What do `sys.path` and the `.pth` file do, and why did the test still fail
  after `src/scout/` existed?
- `dependencies` vs the `dev` group: which goes where, and why `uv add` instead of `uv pip install`?
- Still fuzzy (copy these into the open questions in `progress.md`):

## Command cheat sheet

| Command | What it does |
|---|---|
| `uv sync` | Make `.venv` match `uv.lock` exactly (installs missing, **removes** extras) |
| `uv run CMD` | Sync first, then run `CMD` inside `.venv` |
| `uv add PKG` / `uv add --dev PKG` | Declare in `pyproject.toml`, update `uv.lock`, install |
| `uv remove PKG` | The reverse |
| `uv lock --upgrade-package PKG` | Move one package to the newest version the constraints allow |
| `uv tree` | Show what depends on what |
| `uv sync --no-dev` | Install without the dev group (what a deployment does) |
| `uv build` | Build a wheel (the shippable package) into `dist/` |

## Homework

Do these in a **throwaway playground**, not in this repo, so you can break things freely:

```bash
cd ~/Desktop && uv init --package uv-playground && cd uv-playground
```

For each one, run the commands, look at what happens, and write a one-line answer to the question.

**1. What `--package` adds.** Also run `uv init plain-app` (no `--package`) next to it and compare
the two `pyproject.toml` files and folder trees.
*Q: Which section is missing in `plain-app`, and what would `import plain_app` do from a test?*

**2. Read the lockfile.** `uv add --dev pytest`, then `uv tree`, then open `uv.lock` and find
pytest's entry.
*Q: You only asked for pytest. Why are `pluggy` and `pygments` in the lockfile? What does the
`hash` next to each file protect against?*

**3. Remove the catalogue card.** Run
`uv run python -c "import sys; print(*sys.path, sep='\n')"`, then open
`.venv/lib/python3.*/site-packages/uv_playground.pth`. Delete that `.pth` file and run
`.venv/bin/python -c "import uv_playground"`. Then run `uv sync` and try again (still broken!).
Finally run `uv sync --reinstall-package uv-playground` and try once more.
*Q: What was inside the `.pth` file, and why did deleting it break the import? Why didn't plain
`uv sync` notice? (Hint: look at what's still in `site-packages`.)*

**4. The `uv pip install` trap.** `uv pip install six`, then
`uv run --no-sync python -c "import six"` (works). Now `uv sync` and try the same import again.
*Q: Why did `uv sync` delete `six`? What does this tell you about what Hugging Face would install?*

**5. Dependency groups.** `uv sync --no-dev`, then `.venv/bin/python -c "import pytest"`. Then `uv sync`.
*Q: Why did the import fail? Would pydantic go in `dependencies` or `dev`, and why?*

**6. The lockfile wins.** `uv add "rich==13.0.0"`. Now edit `pyproject.toml` by hand to say
`"rich>=13"` and run `uv lock`. Check which rich version `uv.lock` has. Then run
`uv lock --upgrade-package rich`.
*Q: Why didn't loosening the constraint change the version on its own? Why is that the behaviour you want?*

**7. Two kinds of Python version.** In `pyproject.toml` set `requires-python = ">=3.12"`, then
put `3.11` in `.python-version` and run `uv sync`. Then change it to `3.12` and run `uv sync` again.
*Q: What is `requires-python` for, and what is `.python-version` for?*

**8. Ruff.** `uv add --dev ruff`. Create `src/uv_playground/messy.py` containing:
```python
import sys, os
import json
def f( x ):
    return x+1
```
Run `uv run ruff check .`, then `uv run ruff check --fix .`, then `uv run ruff format .`, and
read the file after each step.
*Q: What did the linter find, and what did the formatter change? Why are they two separate tools?*

**9. Stretch: what gets shipped.** `uv build`, then `unzip -l dist/*.whl`.
*Q: How is this wheel different from the editable install you have in `.venv`?*

## Resources

**Start here (uv, official)**
- [uv docs: Working on projects](https://docs.astral.sh/uv/guides/projects/), the hands-on walkthrough. Read it first.
- [Projects concept](https://docs.astral.sh/uv/concepts/projects/), the mental model behind it.
- [Project layout](https://docs.astral.sh/uv/concepts/projects/layout/): `.venv`, `uv.lock` and `.python-version`.
- [Managing dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/): `dependencies` vs dependency groups.
- [Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/): why `uv sync` removes extras, and when the lock changes.
- [The uv build backend](https://docs.astral.sh/uv/concepts/build-backend/): `uv_build` and `module-name`.

**Why things are the way they are**
- [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/), from the Python Packaging User Guide.
- [Hynek Schlawack: Testing & Packaging](https://hynek.me/articles/testing-packaging/), the classic argument for the src layout.
- [Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/), every section explained.
- [PEP 735: Dependency groups](https://peps.python.org/pep-0735/), the standard behind `[dependency-groups]`.

**How Python finds imports**
- [Python tutorial: The module search path](https://docs.python.org/3/tutorial/modules.html), which covers `sys.path`.
- [`site` module](https://docs.python.org/3/library/site.html): how `.pth` files add folders to `sys.path`.

**The other two tools**
- [Ruff tutorial](https://docs.astral.sh/ruff/tutorial/).
- [pytest: Get started](https://docs.pytest.org/en/stable/getting-started.html), then
  [Good integration practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html), which covers the src layout from pytest's side.

**Interview questions this piece answers:** Why a src layout? pyproject vs lockfile? Why dev
groups? Why uv over pip or Poetry?

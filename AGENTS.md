# AGENTS.md

## Project

- Use `uv` for dependencies and commands; keep settings in `pyproject.toml`.
- Commit `uv.lock`, but not `.venv`, caches, or generated files.
- Run `make` to list commands; use `make install-hooks` to enable Git hooks.
- Run `make check` before committing.
- Keep functions small, focused, and preferably pure; annotate their signatures.
- Use 88-character lines and prefer the standard library over new dependencies.
- Use pytest for normal behavior, edge cases, and bug regression tests.
- Keep `README.md` short: title, description, getting started, and a table of
  contents linking to documentation.
- Organize docs as wiki-style Markdown articles at `docs/<article-slug>.md`,
  including an architecture article and others as relevant.

## Git

- Commit only when asked; keep commits small and focused.
- Use Conventional Commits (`type(scope): description`), with lowercase,
  imperative wording and a subject of at most 50 characters.
- Include a commit body for non-trivial changes.
- Use bullet points to summarize distinct changes.
- Explain motivation and trade-offs when relevant.
- Omit the body when the subject fully explains the change.
- Separate the subject and body with a blank line.
- Wrap commit bodies at 72 characters.

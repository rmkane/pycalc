# AGENTS.md

## Project

- Use `uv` for dependencies and commands; keep settings in `pyproject.toml`.
- Commit `uv.lock`, but not `.venv`, caches, or generated files.
- Run `make` to list commands; use `make install-hooks` to enable Git hooks.
- Run `make check` before committing.
- Keep functions small, focused, and preferably pure; annotate their signatures.
- Use 88-character lines and prefer the standard library over new dependencies.
- Use pytest for normal behavior, edge cases, and bug regression tests.

## Documentation

- Keep `README.md` short with a title, description, getting started guide,
  and a Documentation section that serves as the table of contents.
- Link every `docs/*.md` article from the README using a relative Markdown link.
  Update the index whenever an article is added, renamed, or removed.
- Write focused, wiki-style articles at `docs/<article-slug>.md` and keep
  `docs/architecture.md` current.
- When readers need more context, link directly to the relevant article or
  section using a relative Markdown link. Use descriptive link text and keep
  detailed explanations in one place.
- Update affected articles alongside code changes. Verify local links and
  run relevant examples before finishing.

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

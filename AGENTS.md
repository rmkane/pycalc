# AGENTS.md

## Project

- Use `uv` for dependencies and commands; keep settings in `pyproject.toml`.
- Commit `uv.lock`, but not `.venv`, caches, or generated files.
- Run `make` to list commands; use `make install-hooks` to enable Git hooks.
- Run `make check` before committing.
- Use pytest for normal behavior, edge cases, and bug regression tests.

## Code style

- Keep functions small and focused on one responsibility. Annotate parameters
  and return types, and use names that describe their purpose.
- Give public modules, classes, and functions a short docstring. Explain what the
  signature does not show, such as errors raised or what `None` means.
- Separate concerns. Keep tokenization, parsing, evaluation, and formatting
  independent. Let the CLI and REPL handle input, output, and exit status.
- Prefer pure functions. Pass dependencies explicitly, return results, and
  avoid mutating caller-owned data or shared state.
- Prefer composition. Build larger operations from small functions, as
  `calculate` does by passing the result of `parse_source` to `evaluate`.
- Follow DRY (don't repeat yourself). Give each domain rule a single home.
  Extract shared logic when callers need the same behavior and change together.
- Use guard clauses for invalid inputs and simple cases. Return or raise early
  to keep the main path easy to follow. Use `continue` to skip loop iterations.
- Catch specific exceptions where recovery or a useful diagnostic is possible.
  Preserve the original cause when translating exceptions.
- Keep lines within 88 characters and prefer the standard library over new
  dependencies.

## Documentation

- Keep `README.md` short with a title, description, getting started guide,
  and a Documentation section that serves as the table of contents.
- Link every `docs/*.md` article from the README using a relative Markdown link.
  Update the index whenever an article is added, renamed, or removed.
- Group README links by reader and describe each article in a few words. Split
  an article when it covers more than one task.
- Write focused, wiki-style articles at `docs/<article-slug>.md` and keep
  `docs/architecture.md` current.
- When readers need more context, link directly to the relevant article or
  section using a relative Markdown link. Use descriptive link text and keep
  detailed explanations in one place.
- Update affected articles alongside code changes. Verify local links and
  run relevant examples before finishing.

## Git

- Branch from `develop` and open pull requests into it. Never commit
  directly to `main`. It only fast-forwards to `develop` during a release.
- Rebase on `develop` instead of merging it. Keep history linear.
- Pull requests are squashed. Write the title and description as a commit message
  that follows the rules below.
- Update `docs/repository-settings.md` when CI job names or GitHub rules change.
- Commit only when asked; keep commits small and focused.
- Use Conventional Commits (`type(scope): description`), with lowercase,
  imperative wording and a subject of at most 50 characters.
- Include a commit body for non-trivial changes.
- Use bullet points to summarize distinct changes.
- Explain motivation and trade-offs when relevant.
- Omit the body when the subject fully explains the change.
- Separate the subject and body with a blank line.
- Wrap commit bodies at 72 characters.
- Do not add attributions or trailers, such as `Co-Authored-By`, to commits.

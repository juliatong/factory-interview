# Repository Guidelines

This repository is new and has no code yet. Replace each `TODO` below once the project's stack and tooling are chosen, and keep this file current as conventions develop.

## Project Structure & Module Organization

Suggested layout (adjust to the chosen stack):

- `src/`: application source code, grouped by feature or module.
- `tests/`: automated tests that mirror the `src/` layout (for example, `src/auth/login.*` is tested by `tests/auth/login.test.*`).
- `assets/`: static files such as images, fixtures, and sample data.
- `docs/`: design notes and longer documentation.

TODO: Update this list to match the real directory tree.

## Build, Test, and Development Commands

TODO: Replace these with the project's real commands.

- `<install command>`: install dependencies.
- `<dev command>`: run the project locally.
- `<build command>`: produce a production build.
- `<test command>`: run the full test suite.
- `<lint command>`: run linters and formatters.

Make sure each command works from the repository root.

## Coding Style & Naming Conventions

- Follow the standard formatter and linter for the chosen language, and commit their config files to the repository.
- Use the language's usual naming patterns (for example, `camelCase` functions and `PascalCase` types in TypeScript, `snake_case` in Python).
- Keep functions small and modules focused on one responsibility.
- Add comments only where the reason behind the code is not obvious.

TODO: Name the formatter and linter, and record the indentation width.

## Testing Guidelines

- Add or update tests with every behavior change.
- Name test files after the module they cover.
- Run the full suite and the linters before opening a pull request.

TODO: Name the test framework and any coverage target.

## Commit & Pull Request Guidelines

- Write short, imperative commit subjects (for example, `Add login form validation`). Consider Conventional Commits (`feat:`, `fix:`, `docs:`) if the team prefers them.
- Keep each commit focused on one logical change.
- Pull requests should explain what changed and why, link related issues, list how the change was tested, and include screenshots for UI changes.

## Mission Worker Rules

These rules apply to every session, including Factory Mission workers and validators.

- Keep one command at the repository root that starts the whole app, and document it above.
- Write application logs to files under `logs/` (gitignored), and never log secrets, tokens, or personal data.
- Never commit `.env` files, credentials, or log files.
- Keep each commit to one feature, and run the tests and linters before committing.
- If a required service, key, or decision is missing, stop and report it instead of working around it.

## Security & Configuration Tips

- Never commit secrets. Keep local values in an untracked `.env` file and commit a `.env.example` that lists the required keys.
- Add build output, dependency folders, and local environment files to `.gitignore`.

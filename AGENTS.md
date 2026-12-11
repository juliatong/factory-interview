# Repository Guidelines

A tiny to-do list CLI in Python 3, standard library only. Keep this file current as conventions develop.

## Project Structure & Module Organization

- `todo.py`: the app, both the functions (`add`, `list_items`, `done`, `undone`, `delete`, `clear`) and the CLI.
- `tests/test_todo.py`: automated tests (`unittest`).
- `README.md`: usage and how to run the tests.
- `.github/workflows/tests.yml`: CI that runs the tests on Python 3.9 and 3.12.

The app stores its data in `todo.json` in the current directory (gitignored).

## Build, Test, and Development Commands

- Install: none. The app uses only the Python 3 standard library. Python 3.9 is the oldest supported version.
- Run: `python3 todo.py <command>` (`add "text"`, `list`, `done <id>`, `undone <id>`, `delete <id>`, `clear`).
- Build: none.
- Test: `python3 -m unittest discover -s tests`.
- Lint: no linter is installed. Follow PEP 8.

Run each command from the repository root.

## Coding Style & Naming Conventions

- Follow PEP 8 with 4-space indentation.
- Use `snake_case` for functions and variables and `PascalCase` for classes.
- Keep functions small and modules focused on one responsibility.
- Add comments only where the reason behind the code is not obvious.

## Testing Guidelines

- Add or update tests with every behavior change.
- Name test files after the module they cover.
- Run the full suite before opening a pull request.
- Use `unittest` from the standard library. Each test uses a temporary directory, so tests never touch a real `todo.json`.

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

## Parallel Agent Rules

Several agents may work in this repository at the same time, sharing one checkout. These rules keep their work apart and reviewable.

- Never run `git checkout` or `git switch`, and never edit files, in the main checkout (`/Users/julia/Projects/factory-interview`).
- Start every task in its own worktree from the latest `main`: `git fetch origin && git worktree add ../factory-interview-<area> -b <area> origin/main`. Work, commit, and push only from that folder.
- One feature per pull request. Each PR carries its own code, tests, and docs, and must pass the tests on its own.
- Change only what the task asks. Suggest anything extra in the PR description instead of doing it, and don't edit this file unless the task asks.
- Open draft pull requests to `main`. `main` is protected: the `test (3.9)` and `test (3.12)` checks must pass and the branch must be up to date with `main`. Run the tests locally before pushing, and fix failures in the same branch.
- Never review your own PR. A reviewer checks scope (only what the task asked), bugs, and test quality, and posts findings as PR comments.
- Never merge a pull request. Julia reviews and merges.

## Security & Configuration Tips

- Never commit secrets. Keep local values in an untracked `.env` file and commit a `.env.example` that lists the required keys.
- Add build output, dependency folders, and local environment files to `.gitignore`.

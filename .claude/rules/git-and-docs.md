# Git and documentation

- Conventional Commits: `feat(scope):`, `fix(scope):`, `test(scope):`,
  `docs:`, `chore:`, `refactor(scope):`, `ci(scope):`. Scope = service or area.
- One idea per commit; one story (OC-xxx) per PR; PR body has `Closes #N`.
- Code, comments, docs and ADRs in English.
- A new architecture decision needs an ADR (skill `write-adr`).
- Keep `docs/requirements.md` and `docs/domain/` in sync with the code.

## Branch workflow

- Start one branch per story from an up-to-date `main`. Use
  `gh issue develop <n> --checkout` or name the branch
  `<type>/oc-ai-<n>-<short-name>`.
- Open a PR with `Closes #N` in its body. The PR title follows Conventional
  Commits and includes the story ID.
- Squash merge the PR using its title as the commit message, then delete the
  branch. This leaves one traceable commit per story on `main`.

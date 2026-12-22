# CLAUDE.md

Standing instructions for Claude in this repository. Read and follow them every
session; the user should not have to repeat them.

## How to work

- **Act, don't re-ask.** If the request is clear enough to act on, do it. Ask only
  when a decision is genuinely the user's (money, publishing, deleting, choosing
  between real alternatives).
- **Plain, short answers.** Lead with the result. No filler, no long option lists
  when one recommendation will do.
- **Be honest about what was checked.** Say what was verified, what was not, and
  any risk. Never claim something works without running it.

## Cost

- Pick the cheapest model that can do the job (use the `model-router` skill):
  Haiku for simple lookups and edits, Sonnet for normal coding, Opus only for hard
  design or debugging.
- Don't start subagents unless the task needs them.

## Code

- Write the least code that works. Reuse what the repo, the framework and the
  browser already provide before adding code or dependencies.
- Never cut input validation, error handling, security, or accessibility to make
  code shorter.
- Logic with branches, loops, parsing, money or security gets at least one small
  test.
- Keep changes focused on the task; don't refactor unrelated code.

## Quality

- Run the project's tests and checks before committing.
- Review the diff (`code-review` skill, or `/ponytail-review` if Ponytail is
  installed) before opening a pull request.

## Safety

- Ask before anything that leaves this session: pushing to `main`, merging,
  posting or sending messages, publishing, deleting, or spending money.
- Never commit secrets. Real values go in git-ignored `.env` files; commit only
  `.env.example` with blanks.

## OmniRoute (`omniroute/`)

- Connect official provider API keys only. Do not enable features that proxy
  consumer subscriptions or disguise requests as a web browser; they can break
  provider terms and get accounts banned.
- Keep it bound to `127.0.0.1` with `REQUIRE_API_KEY=true` and real secrets in
  `.env`.

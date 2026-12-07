# Reddit plan, milestones 0b and 0c: tests written, awaiting review

## Finished

- Milestone 0a is merged (pull request #26).
- Milestone 0b, X: draft pull request #30 on branch `feature/x-content-guard` holds the acceptance list and the tests only.
  Red check over the six edited files: 16 failed, 426 passed; CI fails on exactly those 16.
- Milestone 0c, Facebook: draft pull request #31 on branch `feature/facebook-content-guard` holds the acceptance list and the tests only.
  Red check over the seven edited files: 19 failed, 156 passed.
- Pull request #29 (issue #27, device-independent pixel margins) is green on Python 3.10 and 3.14 and waits for review.

## Next

- After the user approves #30: apply the X implementation, update `docs/x-operations.md` and `docs/verified-browsing.md`, run the full path list on both Python versions, the audits and both builds, then the Standards and Spec review.
- After the user approves #31: the same for Facebook with `docs/facebook-operations.md`, after #30 is merged and #31 is rebased.
  Both branches edit `docs/reddit-checklist.md`, so the rebase has one small conflict there.
- Issue #28: fix the import layer audit findings once #29 is merged, then add the audit to CI.

## Where the implementations are

Both guard changes exist as local spikes, kept out of the pull requests until the tests are approved.

- X: `git stash` entry "0b spike: X content guard" in the worktree `../taktik-echo-platform-browser`.
  With it applied, all 442 tests of the six files pass.
- Facebook: `git stash` entry "0c spike: Facebook content guard" in the worktree `../taktik-echo-facebook-guard`.
  With it applied, all Facebook and script tests pass: 2481 passed on Python 3.14.

Stashes are shared by all worktrees of the repository, so each must be applied in its own worktree.

## Blocked on the user

- Review of the draft pull requests #30 and #31, and review and merge of #29.
- Before any physical run: how device screenshots reach a pull request, because `tests/smoke/` is ignored by git and the repository is public.
- Before any physical run: a connected phone; `adb` is not on the PATH of this machine's shell.

## Found on the way

- Three Facebook tests passed against either guard by accident: they expected an old observation to be refused, checked only that some error was raised, and the error came from an unrelated cause.
  They are rewritten in #31 to state the message and that browsing stays valid.
- With an inline source binding, Facebook discards the binding on any failed operation, an unsupported action included.
  That rule is kept; only a decision about another post leaves the binding in place.

## Environment

- Worktrees: `../taktik-echo-platform-browser` (0b), `../taktik-echo-facebook-guard` (0c), `../taktik-echo-device-independence` (#29).
- Interpreters: `~/.cache/taktik-echo-venvs/py314` and `py310`, built from `requirements.lock` and `requirements-dev.txt`.

# Reddit plan, milestone 0a: tests written, awaiting review

## Finished

- The plan is committed as `docs/reddit-plan.md`, and the acceptance list of 0a is in `docs/reddit-checklist.md`.
- GitHub milestone "Reddit platform" holds issues #17 (0a) to #25 (milestone 6).
- Draft PR #26 on branch `feature/platform-browser-base` holds the spec, the checklist and the tests of 0a, with no production code.
- Red check on Python 3.14 over the path list of `browsing.yml`: 6508 passed, 6 skipped, 5 failed, 17 errors.
  All 22 red results are the new tests, red because `taktik.core.shared.platform_browser` does not exist or because the behavior it adds is missing.

## Next

- After the user approves the draft: write `taktik/core/shared/platform_browser.py`, then have `Instagram` and `TikTok` subclass it.
- Design settled by the tests: `checked_workflows` and `connect` as classmethods, `_require_action`, and the guard `_current(observation, *, expanded=False)` over the hooks `_view`, `_shows` and `_post_changed`.
- Instagram keeps unchecked workflow names and both keep the empty workflow set; override the workflow rule on each with the reason.
- Then run both Python versions, the layout audit, ruff on the new module, and both distribution builds, and tick the checklist.

## Blocked on the user

- Review of draft PR #26.
- Before 0b: how device screenshots reach a pull request, because `tests/smoke/` is ignored by git and the repository is public.
- Before 0b: a connected phone; `adb` is not on the PATH of this machine's shell.

## Environment

- Worktree: `../taktik-echo-platform-browser`.
- Interpreters: `~/.cache/taktik-echo-venvs/py314` and `py310`, built from `requirements.lock` and `requirements-dev.txt`.

# Home Reel quick menu with Report post

Base validation revision: `d5bd5c06`; production behavior: `b842d386`.
Exact Facebook pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge remain separate.

## Native failure and reproduction

Bounded Home run `home-release-validation-1795766052475244556` failed with `Cannot verify selected post menu.`
Its last successful checkpoint was 224.049 seconds, with three advances and four Copy links/source returns.
No caption, linked collapse, or promotion traversal passed.
The run separately exercised the empty-detail Unsupported outcome and successful public account recovery into a new Home occurrence.
That recovery receives no caption, advance, or source-return credit.
All 45 source hashes, runner hash, and 178 pin checks matched; cleanup/Gboard passed without screenshots, social mutations, or pending restoration.

The captured public Browser/real Phone/backend failure replay is `replay_menu_original.py` in that run.
It reproduces the exact refusal after one selected-source menu tap.
Startup chrome is synthetic around the preceding native source.
One captured advance selects the actual failing post before its menu tap; the eight quick-menu frames are native and unchanged.

## Diagnosis and proposed correction

The eight native quick-menu frames, 625 through 653, have identical Facebook windows.
All six controls and their labels are visible and uncovered.
The menu combines Close, Interested, Not interested, Save reel, Report post, and More options.
The existing reader recognizes Save reel with Report reel, but lacks the captured Report post alternative.
This rules out transient label clipping and an overlay in the recorded sequence.

The proposed correction adds only this captured signature to existing post-menu recognition.
Menu settlement, exact refreshed action geometry, stale clipboard checks, source identity, and lifecycle guards remain required.
Save reel alone supplies no supported Save state, and Report post introduces no reporting action.
Before correction, four added regressions failed and 51 checks passed, including all missing, hidden, disabled, and foreign signature refusals.
After correction, all 55 inline-Reel menu tests and the 232-test related selection pass.

A separately reviewed `reel_post_menu_probe.py` requires the exact captured Facebook window across three stable reads and an immediate refresh before one More options navigation tap.
It uses a 90-second owned session, records four XML samples, and retains reservation, pin, foreground, cancellation, cleanup, and Gboard checks.
It performs no social mutation or screenshot and grants no coverage credit.
Probe `reel-post-menu-probe-1795766592204210556` passed with one More options tap and four stable expanded-menu samples.
All 45 source hashes, runner hash, 20 pin checks, and cleanup/Gboard passed without screenshots or social mutations.
The expanded menu names the selected author and exposes the existing Copy link control.
This is diagnostic navigation evidence, not Copy link or source-return credit.

The correction is implemented only in `ui/screen.py`.
Four anonymized native fixtures preserve both windows, geometry, all non-text attributes, and raw source hashes.
The existing inline-Reel menu tests now also exercise the captured Report post variant and its native advance.
The public replay passes with the captured source and both native menus; startup, clipboard receipt, and source-return ordering remain explicitly synthetic.
The original failure replay is preserved separately.
Both final implementation reviews cleared the candidate.
Independent Spec passed 208 related checks; Standards passed 55 focused checks; both passed the public replay.
All 266 fixture hashes, lint, formatting, layout, and whitespace checks pass.
Both sequential builds verified 72 wheel and 76 source-distribution files per runtime.
Python 3.10 passed 5,238 tests with six skips in 535.22 seconds; Python 3.14 passed 5,238 tests with six skips in 443.85 seconds.
All automated gates pass; bounded repaired-action evidence remains pending.

The targeted `reel_report_post_link_validation.py` runner cleared both independent review axes.
It requires this operation's complete native quick-menu signature, a verified Copy link, original occurrence retention, and a verified Home successor.
It permits at most thirteen links and twelve seeking advances, plus a target successor advance, within a 480-second operation deadline and 600-second owned session.
All account, ownership, reservation, pin, foreground, cancellation, cleanup, and Gboard guards remain; social mutations and screenshots are absent.
Target recognition and bounded-loop behavior passed independent offline checks.
Its result remains separate from the unchanged full Home coverage gate.

# Facebook initial menu-label readiness

Base revision: `f11a9aa6`.
Exact pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge remain separate.

## Failure and reproduction

Combined Home run `home-release-validation-1795689053741047556` stopped with `The selected post menu changed before the action.`
Its last successful checkpoint was 429.949 seconds, not exact failure duration, with eight advances, eight links/source returns, two linked top32 caption collapses, and no promotion traversal.
All 44 source hashes, runner hash, and 348 pin checks matched.
Cleanup/Gboard passed without screenshots or social mutations.

The public Browser/real Phone replay `replay_menu_label_readiness_original.py` reproduces the refusal after one source-menu tap.
The captured menu frames are 1149 and 1153, following source frame 1145.
Seven control identities/states and thirteen span texts remain unchanged.
The first child `Not interested` label extends three pixels above its equal-size native wrapper.
The next frame exposes that label while the Close and feedback controls translate upward five pixels.
The child then moves with its wrapper, correcting its relative offset by three pixels.
Global visibility correctly reports the initial child as clipped.
The old readiness comparison interprets its clearance as a changed menu.
A separate public regression also shows that a persistently clipped label previously became actionable after three unchanged samples.

The reviewed read-only probe `menu-label-readiness-1795689898735127664` refused because Facebook had returned to Home and the exact source menu was unavailable.
It performed no menu tap and earns no coverage credit.
All 44 source hashes, runner hash, four pin checks, cleanup, and Gboard restoration passed.
The initial sandbox attempt never acquired the account lock and never started a Phone session.

## Candidate

The reader retains separate ownership and wrapper geometry for inert native child labels beneath exposed menu buttons.
It recognizes only the captured equal-size wrapper shape with zero to three pixels of upward clipping, native enabled/visible ancestry, and unique span/control ownership.
It does not change native span visibility or global `exposed()` behavior.

Initial readiness can compare a clipped label at its validated wrapper position while retaining all text, control identities/states, ownership, row order, dimensions, and other geometry checks.
Unknown clipping or unrelated changes refuse.
Pending labels earn no stable-sample credit.
Once clear, three stable exposed samples are required within the existing eight-read budget.
Clipping returning after clearance refuses, including immediately before input.
Notification handling requires an already clear reference; final action refresh, clipboard freshness, foreground/pin checks, cancellation, and deadlines remain strict.

Three anonymized captured-derived fixtures preserve raw-source hashes and original Facebook node geometry.
Their manifest explicitly marks them as synthetic variants because the SystemUI status-bar window was removed.
That extraction removes a status-bar overlay from the source fixture while preserving observed post/control bounds; the two menu interpretations are unchanged.
The separate raw public replay retains both captured native windows.
The public replay passes using captured source/menu frames with explicitly synthetic expanded options, clipboard receipt, and source-return ordering.
That replay is not physical repaired-action evidence.

## Validation

The initial focused regression run was red: clearance refused, and persistent clipping unexpectedly allowed menu input.
The first candidate passed all 81 initial new/existing menu-label, menu-readiness, and overlay checks.
All 34 initial malformed-layout, ownership, clipboard, and lifecycle regressions passed.
Spec review found that missing optional-row bounds could raise a reader exception; a direct reader regression reproduced it before a required owner-bounds guard was added.
The complete pre-review compatibility selections passed 5,196 tests with six skips per runtime, but predate that guard and are being rerun.
Final Standards/Spec reviews, both complete compatibility selections, and both sequential builds are complete.
Bounded native validation and a new three-hour mixed soak remain required.
No phone run is active.

Final Spec re-review cleared the owner-bounds correction, with 35 focused checks independently passing.
All 103 combined menu-label, readiness, and notification checks pass.
Both sequential builds verify 72 wheel and 76 source-distribution files against checkout contents.
Standards review requested explicit labeling of the extracted-window fixtures; the manifest and this handoff now record that transformation.

Both final review axes clear production and the unchanged bounded Home runner.
Standards independently passed all 103 combined checks; its minor PR wording correction now distinguishes expansion preflight from later collapse/source-return verification.
Python 3.10 passed 5,197 tests with six skips in 735.06 seconds; Python 3.14 passed 5,197 tests with six skips in 614.81 seconds.
All 258 fixture hashes, lint, formatting, repository layout, and whitespace checks pass.
The scoped repair was committed before bounded native validation.

The menu-label repair is committed as `c000fa7a`.
Bounded run `home-release-validation-1795704659431897246` reached its 720-second operations deadline without required promotion coverage.
Its last successful checkpoint was 711.508 seconds, with 13 advances, 13 links/source returns, and two linked top32 caption returns.
No promotion title appeared in any captured XML, so no traversal attempt or success is credited.
All 45 source hashes and the runner hash matched; 541 pin checks succeeded and one was cancelled at the deadline.
Cleanup/Gboard passed without social mutations, pending restoration, or screenshots.
All 107 menu samples were clear; physical clipping clearance remains unobserved.
The historical run remains failed and the combined gate remains incomplete.
The next runner candidate stops redundant Copy links after six verified links to prioritize advancement while retaining every mandatory coverage requirement and deadline.
No soak has restarted.

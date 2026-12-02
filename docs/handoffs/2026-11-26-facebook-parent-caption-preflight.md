# Facebook parent-caption expansion preflight

Base revision: `96df185d`.
Exact pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge remain separate.

## Captured failure and reproduction

Combined Home run `home-release-validation-1795687339121264031` failed with `No safe native expanded-caption collapse target.`
The last successful checkpoint was 95.816 seconds, not exact failure duration, with two verified advances and three Copy links/source returns.
All 44 source hashes, runner hash, and 115 pin checks matched; cleanup/Gboard passed with no screenshots or social mutations.
No phone run remains active.

`replay_inline_mention.py` in that run reproduces the error through public Browser and real Phone/backend with captured transport in under one second.
The source is collapsed native frame `read-00401-hierarchy.xml`, and expansion frames 405 and 409 agree.
The source caption begins at y=2008, while native profile-link and more descendants begin at y=1999, nine pixels above their parent.
Those descendants are already unexposed in the collapsed state, so they are absent from the actionable controls.
The generic parent-caption fallback then taps across their unknown hit areas.
In the expanded state the first-line profile link still has invalid parent containment, and the final collapse guard correctly refuses.
The native expansion tap happened at `(872, 2027)`; no collapse tap occurred.

## Diagnosis and intended acceptance

The ranked explanations were a first-line profile link leaving no safe leading collapse band, invalid child containment, and an unsupported inline layout.
The original collapsed capture proves invalid child containment was known before expansion.
This is a preflight problem; the existing descendant geometry and final collapse refusal must remain strict.
The proposed Home parent-caption fallback requires the already computed safe caption region, confines expansion input to it, and refuses unsupported before any tap if no region exists.
Explicit exposed more/See more controls retain their current path.
Both design reviews accepted preflight refusal and constrained parent input.
The first implementation reused collapse geometry, but four existing captured regressions exposed legitimate expansion through a sole overhanging more child.
The refined candidate derives separate expansion geometry through shared checks and permits only that same-action child exemption.
Collapse geometry remains unchanged.
Acceptance requires a public refusal regression with zero taps on this captured source, successful existing safe fallback paths, and unchanged final expanded-caption checks.
The bounded runner must record this known unsupported opportunity without counting it as a successful caption read.

## Candidate and validation

Only one direct native, enabled, visible leaf more/See more Button with known geometry intersecting the parent can be exempted during expansion.
Every other competing descendant retains strict geometry checks, including the captured first-line profile mention.
The Home parent-caption fallback requires a contained expansion region and taps only there; explicit exposed more controls and Reels retain their existing paths.
The four new public checks were red before correction, including three safe competing-link seeds whose old expansion taps landed below the safe leading region.
Thirteen final focused tests pass, and the existing 80-case related selection passed before nine additional malformed-More checks were added.
The original captured public replay now refuses unsupported before any input; it grants no caption-reading or source-restoration credit.
Two anonymized fixtures preserve original node geometry and raw hashes.

The combined Home runner now records known unsafe parent-fallback opportunities as unavailable without calling the caption action.
Its requirements for two actual expansions, one verified linked top32 collapse, six advances, links/source returns, elapsed time, and a genuine promotion traversal remain mandatory.
The existing soak already handles explicit unsupported inspection by recording unavailable coverage and verified recovery.
Both final review axes cleared production and runner behavior; the related selection passed 124 tests, while independent reviews passed 61 and 78 focused checks.
Python 3.10 passed 5,162 tests with six skips in 596.59 seconds; Python 3.14 passed 5,162 tests with six skips in 475.88 seconds.
Both sequential builds verified 71 wheel and 75 sdist files per runtime.
All 255 fixture hashes, lint, formatting, layout, and whitespace checks passed.
The bounded run on committed `f11a9aa6` subsequently verified eight advances, eight links/source returns, and two linked top32 caption collapses before a separate initial menu-label readiness refusal.
All source/runner hashes, 348 pin checks, cleanup, and Gboard restoration passed.
The complete bounded gate remains incomplete because no promotion traversal was verified.
See the [menu-label follow-up](2026-11-26-facebook-menu-label-readiness.md).

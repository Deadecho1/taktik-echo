# Facebook feedback prompt as post-body movement evidence

Base revision: `19327311`.
Exact pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge remain separate.

## Failure and tight reproduction

Combined production run `home-release-validation-1795683727971500397` failed with `Facebook browsing context was lost.` after seven verified advances, eight Copy links/source returns, and one linked-caption top32 collapse/source return.
The last successful loop checkpoint was 370.894 seconds, not the exact failure duration.
All 44 source hashes, runner hash, and 322 version checks matched.
Cleanup/Gboard passed; no screenshot or social mutation was taken.
Promotion-to-successor validation remains open.

`replay_home_advance.py` in that directory reproduces the exact error through public Browser and real Phone/backend with captured transport in under one second.
It starts from native frame 1089 and consumes nine ordered scroll frames through 1125.
Between frames 1121 and 1125, the caption's top clips at the status-bar boundary while the photo and native feedback prompt move by -32 pixels.
The clipping safeguard correctly rejects the caption geometry, leaving only one usable photo anchor.
The native prompt is recognized for caption exclusion but currently supplies no navigation evidence.

The ranked hypotheses were missing feedback anchors, missing shopping-label anchors, and a real feed discontinuity.
Adding only the prompt title to the existing post-body evidence in an offline diagnostic restores -32-pixel movement.
The proposed seam keeps the prompt bound to the existing caption/media key and retained owner, without supplying post attribution, action targets, or gesture surfaces.
Motion predicates, clipping checks, and attempt limits remain unchanged.
Ten anonymized native fixtures preserve all captured geometry and raw hashes.
The initial focused run reported two failures and 23 passes, including the public replay regression.

## Bounded continuation diagnostic

`feedback_continuation_probe.py` requires the exact captured source signature at startup and a unique body key matching that source on each diagnostic gesture.
It allows at most eight scrolls within a 180-second owned session with locks, reservations, foreground/version checks, cancellation, and checked cleanup/Gboard restoration.
The only added Photo exception identifies the validated native image node itself within that source row; all competing controls remain excluded.
Both review axes reproduced and cleared a same-label, same-bounds competing Button case after this guard was corrected.
Before input, the runner compares both parsed Screen and the complete native Facebook window.
It requests no taps, screenshots, social mutations, or production coverage credit.

The exact-source probe `feedback-continuation-probe-1795684828302187538` refused before any scroll because Facebook had replaced the source.
All 44 source hashes, runner hash, and four pin checks matched; cleanup/Gboard passed with no screenshots or social mutations.
No production coverage is credited to this unavailable-target probe.

## Candidate

The candidate appends one strictly recognized flat-prompt title anchor to the existing post-body navigation module.
It requires one native title, exact title/Close/action hierarchy, noninteractive native containers through the feed row, ordered and contained controls, and fully visible uncovered evidence.
The source caption/media key and retained owner remain unchanged; the prompt supplies no observation, caption, action target, or gesture surface.
The final focused suite passed 26 checks and the related selection passed 216.
Spec review reproduced a false-motion case when only the prompt moved inside a stationary body.
That regression was made red before the candidate was restricted to a single title anchor, which cannot satisfy the unchanged independent-geometry movement rule on its own.
The public replay retains all nine native movement frames and then explicitly cancels at the uncaptured successor boundary, without completed-advance credit.
Both final review axes cleared the single-title correction; Spec independently passed the 216 related checks and Standards verified privacy/provenance plus malformed ancestor/control variants.
Python 3.10 passed 5,121 tests with six skips in 446.20 seconds; Python 3.14 passed 5,121 tests with six skips in 370.61 seconds.
Both sequential distribution builds verified 71 wheel and 75 sdist files per runtime.
All 250 fixture hashes, lint, formatting, layout, and whitespace checks passed.
Bounded production validation remains pending; no new three-hour soak has started.

## Subsequent bounded production menu failure

Combined run `home-release-validation-1795685598322793179` on `55547bb7` failed with `Cannot verify selected post menu.`
Its last successful checkpoint was 239.635 seconds, with four verified advances, four Copy links/source returns, and one plain-caption expansion/collapse.
No linked collapse or promotion traversal was recorded.
All 44 source hashes, runner hash, and 192 exact-version checks matched; cleanup/Gboard passed without screenshots, social mutations, or pending mutation.
The source is a native 360-photo post whose quick menu contains Interested, Not interested, Save 360 photo, Report photo, AI content, and More options.
Eight post-tap XML samples retain the same unsupported menu.
The public Browser/real Phone replay `replay_photo_menu.py` in that run reproduces the exact refusal with one source-menu tap.
No feedback-motion regression was observed, but complete bounded validation and promotion traversal remain open, and no new soak has started.

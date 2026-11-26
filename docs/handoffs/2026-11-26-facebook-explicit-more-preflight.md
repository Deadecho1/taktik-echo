# Facebook explicit More caption preflight

Base revision: `8b4a17ac`, with production source matching menu-label repair `c000fa7a`.
Pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; publication and merge remain separate actions.

## Native failure and reproduction

The second bounded Home run, `home-release-validation-1795705572064879104`, stopped with `No safe native expanded-caption collapse target.`
Its last successful checkpoint was 295.839 seconds, with six advances, six links/source returns, one linked caption return, and no promotion traversal.
All 45 source hashes, runner hash, and 250 pin checks matched; cleanup/Gboard passed without screenshots or social mutations.
No phone run remains active.

The public Browser/real Phone replay `replay_explicit_more_preflight_original.py` reproduces the exact refusal after one explicit `more` expansion tap.
Collapsed frame 809 and expanded frames 813/817 show a profile-link child beginning nine pixels above its clickable caption parent.
The explicit `more` control is fully exposed on the second line.
The collapsed reader already reports no safe parent-caption expansion region, but the explicit control bypasses that preflight.
Expansion retains the same invalid profile-link geometry, and the unchanged final collapse guard correctly refuses.
This is the same known-before-input class as the prior parent-fallback repair, now through the explicit control path.

## Scoped correction

The reader distinguishes a known blocked clickable caption from a nonclickable caption with a separate native detail control.
Home caption inspection refuses a known blocked parent before either an explicit More tap or parent fallback.
Supported explicit controls under nonclickable captions retain their detail path, and safe explicit controls retain their own input bounds.
Parent fallback still uses only the computed safe expansion region.
Reels and final expanded-caption collapse checks remain unchanged.
The existing blank-leading-line regression now verifies refusal before expansion because that unsafe condition is already present in its collapsed fixture.
No reading or restoration success is credited for an operation refused before input.

Two anonymized native fixtures retain both captured windows and all node geometry.
SystemUI notification/status text, author names, profile mentions, and authored captions are anonymized; source hashes remain in the manifest.
The public raw replay now verifies unsupported refusal before any tap.
This does not claim physical successful caption expansion or collapse for the unsupported layout.

The bounded runner records this known unsupported opportunity without calling the caption action or granting success credit.
Its explicit six-link minimum, caption and linked-collapse requirements, promotion traversal, advancement, duration, and lifecycle safeguards remain mandatory.
Both final review axes cleared production and the bounded runner.
All 137 related checks pass; independent Spec and Standards reviews passed 93 and 85 checks respectively.
Python 3.10 passed 5,198 tests with six skips in 509.48 seconds; Python 3.14 passed 5,198 tests with six skips in 424.36 seconds.
All 260 fixture hashes, lint, formatting, layout, and whitespace checks pass.
Both sequential builds verify 72 wheel and 76 source-distribution files per runtime.
The correction is ready to commit before bounded native validation.
The three-hour mixed soak remains incomplete.

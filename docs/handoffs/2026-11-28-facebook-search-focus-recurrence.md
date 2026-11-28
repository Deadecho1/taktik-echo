# Facebook search focus recurrence

Production revision: `99a88b4f77e681168b3bed261cde2979d5f7e27a`.
Documentation checkpoint: `aeb042b97266c5ce6cfc74e729b41360a5699577`.
The user authorized continuing the validation and repair loop.
Publication and merge remain separate, and neither has occurred.
The unrelated X edit retains SHA256 `2f73230bb25776e3d8ee3dc7977f9d92cef5d728953d22200e52e6574e69b319`.
Saved screenshots must not be loaded into the conversation.

## Completed mixed soak

Session `20110` completed and was polled: failed.
Output: `soak-1795817441090258677`.
The exact pin remains `587.0.0.39.55` / `707414324` on Pixel 4a `0A031JEC221805`.
The unchanged reviewed soak runner has SHA256 `92fd1eb55f37955641729f61e162ab8097cd765cb23d176f5188e3b51893f007`.
The failure was `InteractionError: Text focus changed; nothing submitted.` while entering search.
The last successful progress checkpoint was 3700.243 seconds, not exact failure duration.
The run verified 42 Reel and 28 Home advances, 69 opaque links, six caption inspections, and one source-bound Home image crop `[0, 1988, 1080, 2274]`.
All 46 source hashes match the recorded commit and working source; the saved runner hash also matches.
All 3,062 version checks passed.
Checked cleanup, Gboard restoration, and restoration of initial-off Save, Follow, and Like passed.
No mutation remains pending.
One native SECURE screenshot was unavailable; 93 saved PNGs remain unreviewed.
No three-hour, dedicated Reel Photo, direct-link, or long-caption completion credit is granted.
The complete audit is saved as `audit.json` in the raw output directory.

## Unavailable caption encountered

Home caption inspection reported `No safe native expanded-caption collapse target.` as Unsupported and recovered explicitly.
Native frames `read-05356-hierarchy.xml`, `read-05360-hierarchy.xml`, `read-05364-hierarchy.xml`, and `read-05368-hierarchy.xml` retain the pre-tap, expanded, and final stable evidence.
There was one expansion tap and one inspection scroll, with no collapse tap before explicit recovery.
The final caption bounds were `[33, 1802, 1047, 2042]` and contained four non-URL native buttons.
The reviewed full-width-link helper rejects these frames because they contain no unique full-width HTTPS link.
The exact full-width-link acceptance target therefore remains uncredited.
The local `unavailable-caption-audit.json` records this distinction.

## Search reproduction

The earlier captured search-focus replay still fails with one typing chunk and no submission.
The ordinary public-path native probe, session `34986`, also reproduced the same error on unchanged production.
Output: `search-focus-probe-1795821321471101907`.
The field was focused before and after clearing, then retained `anom` after one eight-character helper call and lost focus.
Its width changed from 882 to 761 pixels.
The retained value is not a prefix of `astronomy`, so no prefix continuation is justified.
All 46 source hashes, 21 pin checks, checked cleanup, and Gboard restoration passed without screenshots, submissions, or social mutations.
The probe's saved runner matches local SHA256 `54d59e3b3aa8ce1c8f7b06d0b2c8c6c027b5cdbee8f2c3f55adcd81b0331e791`; the older runner does not record that hash in its result schema.

The fresh native two-frame public Browser and real Phone/backend replay is:

```sh
/tmp/facebook-py314/bin/python tests/smoke/facebook/search-focus-probe-1795821321471101907/replay_focus.py
```

It reproduces the exact refusal twice in under a second per run with simulated keyboard transport and synthetic account startup.
No production correction is claimed.

## Bounded diagnostic

Session `27364` completed and was polled: failed, output `search-focus-diagnostic-1795821410459917774`.
This diagnostic disables simulated typos and tests a single additional character only after an exact retained query prefix, explicit native Search refocus, and fresh focus verification.
It does not submit after the original failure and receives no production acceptance credit.
It retained exactly `a` after the first typing chunk and lost focus.
Explicit refocus restored focus, but native frame `field-006-1795821446707802484.xml` contained a second small Facebook window at `[135, 222, 245, 332]` in addition to the full-screen Facebook window.
The strict field resolver refused the ambiguous window before another character or submission.
All 46 recorded-commit source hashes, saved runner hash, 12 pin checks, checked cleanup, and Gboard restoration passed.

Candidate `search_prefix_readiness_diagnostic.py` adds at most eight no-input field reads after refocus for that exact ambiguous-window error.
It still requires the same retained prefix and fresh focus before the one-character probe.
Candidate SHA256: `3a53510ee25b6398edc9ad46d762b3ff16bc075373862f42902bd2c5c1385039`.
Both independent diagnostic reviews cleared the exact candidate hash: 16 Standards and 24 Spec scenarios passed.
Readiness diagnostic session `69119` completed and was polled: passed both queries without entering the diagnostic refocus path, output `search-prefix-readiness-1795851179768631883`.
All 46 source hashes, saved runner hash, 48 pin checks, cleanup, and Gboard restoration passed.
Its 54.929-second result has no production acceptance or refocus-repair credit because typing overrides were enabled and the target path was absent.
The second readiness diagnostic, session `25438`, completed and was polled: passed both queries in 57.511 seconds, output `search-prefix-readiness-1795851339826795751`.
All 46 source hashes, saved runner hash, 49 pin checks, cleanup, and Gboard passed; the refocus path again did not execute and no production acceptance credit is granted.
Ordinary production typing probe session `1616` completed and was polled: passed in 92.934 seconds, output `search-focus-probe-1795851482984285938`.
It verified Home-to-Search query entry, replacement from `astronomy` to `space science`, exact readback, Reels-category selection, and a successor for each query.
All 46 recorded-commit source hashes, saved runner hash, 58 pin checks, cleanup, and Gboard passed without screenshots or social mutations.
Both maintained focus-loss regressions passed on Python 3.14.
The intermittent native focus failure remains unresolved; no production correction or refocus-repair credit is claimed.
No phone operation is active; restart the user-directed mixed soak loop next.
Do not start concurrent phone operations.

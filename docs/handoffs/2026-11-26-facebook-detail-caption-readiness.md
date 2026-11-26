# Facebook native detail caption readiness

Base revision: `07260fd3`, explicit More preflight.
Pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete; no publication or merge is authorized by this record.

## Failure

Bounded Home run `home-release-validation-1795724119553956518` failed with `Native detail does not match the selected outer post.`
Its last successful checkpoint was 109.044 seconds, with two advances, three links/source returns, one caption return, no linked collapse, and no promotion traversal.
All 45 source hashes, runner hash, and 133 pin checks matched.
Cleanup/Gboard passed without screenshots or social mutations.
No phone run is active.

Public Browser/real Phone reproduction `replay_detail_readiness.py` reproduces the exact mismatch after one explicit More tap.
Collapsed source frame 433 contains readable text; detail frame 437 has matching author/date/audience and detail title but no native caption text.
The raw XML contains the translation control, image, and comment composer, so this is not merely a caption-classification omission.
The possibilities are delayed accessibility text, persistent inaccessible text, or a different detail source with the same header.
The probe results and proposed classification are recorded below.

## Read-only diagnostic

`detail_readiness_probe.py` is prepared to collect eight XML-only samples in one 90-second owned session.
After launch it performs no taps, gestures, text entry, screenshots, or social actions.
It retains exact pin, foreground, lock, reservation, cancellation, deadline, cleanup, and keyboard checks.
It requires the captured header/title and, if text appears, the source caption prefix.
It grants no coverage credit.
Author/date/audience/title agreement alone cannot distinguish another post by the same author when text is absent.
A successful sample collection must not be called verified source identity or proof of a persistent accessibility gap.

## Probe result and capability classification

Read-only probe `detail-readiness-1795724464318873809` collected eight samples, all without caption text.
All 45 source hashes, runner hash, 19 pin checks, and cleanup/Gboard passed.
It made no content action or screenshot and grants no caption/source credit.
No matching text appearance was captured, so no readiness wait or relaxed source comparison is justified.

Both design reviews accepted a narrow capability classification within the existing operation boundary.
Exactly one detail post with a matching author/audience header, an empty body tuple, and no shared attribution now raises Unsupported and invalidates browsing.
This classifies missing caption evidence without asserting that the detail is the selected post.
Wrong headers, ambiguous/shared attribution, and nonempty conflicting body text retain the existing hard failure.
The original single expansion tap is preserved, with no subsequent inspection Back or reading/return credit.

The runner catches only that specific Unsupported caption outcome, records unavailable text with continuity unverified, saves the evidence, and invokes public account/context recovery.
Successful recovery creates a new occurrence and immediately starts a new loop.
It grants no caption, linked-collapse, advancement, or source-return credit.
Recovery failures and lifecycle interruptions propagate; the original Phone deadline and every completion requirement remain in force.

Two anonymized fixtures retain both native windows, non-text attributes, and original source hashes.
The raw replay passes the unsupported classification without changing its captured transport sequence.
The original failure remains saved separately.
Both final implementation reviews cleared production and the runner.
The parent passed 101 related checks; independent Spec and Standards reviews passed 105 and 97 checks.
All 262 fixture hashes, lint, formatting, repository layout, and whitespace checks pass.
Both sequential builds verify 72 wheel and 76 source-distribution files per runtime.
Python 3.10 passed 5,210 tests with six skips in 600.77 seconds; Python 3.14 passed 5,210 tests with six skips in 487.20 seconds.
The candidate was committed before bounded native validation.

The capability classification is committed as `b842d386`.
Bounded native run `home-release-validation-1795725458482145419` reached the 720-second operations deadline before completing required coverage.
Its last successful checkpoint was 711.750 seconds, with 22 verified Home advances, six links/source returns, and one linked top32 caption return.
A second caption return and native promotion traversal remain missing.
No promotion title appeared in any captured XML.
Two known unsafe caption opportunities were recorded unavailable before input.
The empty-detail capability outcome did not recur, so its native recovery path remains unobserved.
All 45 source hashes and runner hash matched; all 546 recorded pin checks succeeded.
Cleanup/Gboard passed without screenshots, social mutations, or pending restoration.
All 49 menu samples were uncovered and had no pending child label, so native clipping clearance remains unobserved.
The failed run is not relabeled as passed; no three-hour mixed soak was started.
No phone run is active.
Further progress on the bounded gate requires eligible native caption and promotion opportunities.

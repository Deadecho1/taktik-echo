# Facebook Follow reversion and native source replacement

HEAD: `79486ec7fe34e63a4167b6bc3d642d542b6ee7d7`; production and recorded soak revision: `c4cb66c8e772ebd86d2657f9b3405448f9bfbc2c`.
Preserve the unrelated X edit; publication and merge remain separate.
Never open screenshots or run concurrent phone operations.

## Failed soak and native state

Fresh soak session `83595` completed and was polled: `Facebook social outcome is unverified; do not repeat it. The selected Facebook occurrence changed outside navigation.`
Output: `soak-back-diagnostic-1795888053198392148`.
Last saved progress was 99.931 seconds, not exact failure duration.
Save restored; no advances completed.
All 49 recorded-commit/current source hashes, runner hash, 147 pin checks, checked cleanup, and both Gboard checks passed.
One PNG remains unopened.
The historical result retains its pending Follow marker and failed status.

One checked Follow tap occurred at event 557 from native profile frame 380.
The same original author's profile showed Following at frames 400/404/408.
Three reopened visits bound to the original Reel then showed the initial primary Follow state: 420/424/428, 440/444/448, and 460/464/468.
The source frames preceding those profile taps were 416, 436, and 456, all with the original content key and author control.
The final Android Back exposed a different author and content key at frame 472.
No Unfollow tap occurred.

The separate `mutation-resolution.json` verifies the source/profile bindings, one Follow input, nine native off-state samples across three reopenings, real source replacement, and successful cleanup.
The initial off state was observed again; no additional social mutation is indicated by that evidence.
The failed result and pending marker remain unchanged as historical exception-path evidence.
This is not a passing automated round trip.
The reasons for the native relationship reversion and Reel replacement remain unresolved.
The precedent and distinction are recorded in [the earlier Unfollow source-return handoff](2026-11-24-facebook-unfollow-source-return.md).

## Reproduction and classification

The public Browser/real Phone/backend `replay_follow_reversion.py` reproduces twice with the unchanged native source/profile XML and simulated startup/transport.
Its `--minimal` mode omits the four transient profile-loading reads and reproduces twice.
Both require exactly one Follow tap, no Unfollow tap, three reopened off-state profiles, uncertainty, and invalid browsing after the actual source replacement.
The existing implementation correctly refuses the unsolicited source change and does not repeat the social mutation.
No production behavior change is proposed.

## Bounded continuation

`follow_reversion_validation.py` requires one public Follow/Unfollow round trip on a different creator with a known initial off state, original-source restoration, and a verified Reel successor.
It conservatively excludes the failed creator's display name and source key from mutation eligibility, scans at most twelve candidates, and preserves 480/600-second deadlines.
It records mutation attempts and retains a pending marker on failure.
Account/device ownership, reservations, account/source/foreground/version guards, cancellation, checked cleanup, and Gboard checks remain mandatory.
No screenshots are captured.
Runner SHA256: `41682a2b7639dda8bc7883eb0bb7acae9e22860a919413c1590bad326a84abb9`.

`soak_follow_exclusion.py` preserves the existing diagnostic mixed-soak behavior and adds the same conservative Follow exclusion before any relationship input.
The excluded creator receives unavailable coverage, never success credit; the Follow-restoration requirement remains mandatory on another eligible creator.
Its source run, author, and source key are recorded in provenance.
Runner SHA256: `a5fc5e2cf25303e40a83fb48f35dc3004e3cb3bd044b9e9691ce4ba9766569a9`.
Both runners require independent review before physical use.
No phone operation is active.

Both Spec and Standards reviews cleared the forensic resolution and both runners without findings at the hashes above.
The forensic audit SHA256 is `b0107376a416590490a7c37d454782522d46e1122a85c7bcd82a024fa136603d`; its resolution JSON SHA256 is `4d9d8b9592b247a2a909e59afad6fb0c2103a889f2f7be0ff843e05edf24cfcb`.
All 28 existing Follow regressions passed; production is unchanged from the fully validated caption-edge correction.
Bounded native Follow acceptance on another creator is next.

First bounded session `60652` completed and was polled: unavailable initial relationship before any social mutation.
Output: `follow-reversion-validation-1795888631157480011`.
All 49 hashes, runner hash, 23 pin checks, cleanup/Gboard passed; no pending mutation or screenshots.
The runner now records only getter `Status.UNSUPPORTED` as unavailable, recovers through the public browser, and verifies advancement before inspecting the next candidate.
Uncertainty, unknown state, and other errors still stop; all candidate/deadline/exclusion/restoration bounds remain unchanged.
Both review axes cleared the updated runner SHA256 `464eddfb33021023c737c9965e64b6929efdc94cef20ddd146053795abcc041b`.

## Passed bounded Follow acceptance

Session `75980` completed and was polled: passed in 159.564 seconds.
Output: `follow-reversion-validation-1795888786559139158`; recorded revision `03b2eeb94eb3f3fe79ce720732418c78c4234412`.
One public known-off Follow/Unfollow round trip on another creator restored the initial state and original occurrence, then verified one successor.
The native audit confirmed exactly one Follow from frame 125 and one Unfollow from frame 333.
All 49 recorded-commit/current source hashes, runner hash, 146 pin checks, checked cleanup, and both Gboard checks passed.
No mutation is pending; no screenshot occurred.
Production remains unchanged from `c4cb66c8`.
The reviewed fresh 10,800-second `soak_follow_exclusion.py` run is next; the failed creator remains excluded from Follow eligibility and all coverage requirements remain mandatory.

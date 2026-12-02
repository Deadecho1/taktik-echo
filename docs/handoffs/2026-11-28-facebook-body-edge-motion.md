# Facebook Home caption-edge movement

Base checkpoint: `25a85bae00d3141bd7f04b7d8a5ff58cafeeddb7`; production Settings exit correction: `06aa1e257e3ce762b3cfa685c237a6153d67f966`.
Preserve the unrelated X edit; publication and merge remain separate.
Never open screenshots or run concurrent phone operations.

## Failed soak and lifecycle audit

Fresh 10,800-second soak session `16202` completed and was polled: failed with `Cannot verify a successor within the Facebook advance limit.`
Output: `soak-back-diagnostic-1795884095391552177`.
Last saved progress was 2076.244 seconds, not exact failure duration.
The run verified 42 Reel advances, two Home advances, 45 opaque links, three caption checks, comments/profile, image, and video.
Save, Follow, and Like restored their initial states; no mutation remains pending.
All 49 recorded-commit/current source hashes, runner hash, 1,996 version checks, checked cleanup, and both Gboard checks passed.
One native SECURE capture was unavailable; 64 PNGs remain unopened.
The canonical Settings return into Home succeeded.
No three-hour completion or Search transition is claimed; failed durations cannot combine.

## Native reproduction

The final advance starts from native frame 5543.
Seventeen scrolls reach frames 5547 through 5611.
Frame 5579 contains a fully visible long caption at `[33,160,1047,281]` and native Reel media at `[0,281,1080,1631]`.
Frame 5583 clips the same caption to `[33,136,1047,228]` at the full-width status overlay and translates the intact media by 53 pixels.
The native Reels tray becomes usable in that second frame.
The old motion check discards the nonrigid caption bounds, leaving one ordinary media anchor, so it retains frame 5579 as its last verified reference.
Eight later frames cannot reconnect movement to that old reference, despite consecutive native tray movement.

`replay_home_advance.py` reproduced twice through the public browser and real Phone/backend with simulated transport.
Its `--minimal` variant begins at the last observable source frame 5567 and reproduces in eleven gestures, twice.
Startup chrome is synthetic; all advancement XML is unchanged.
The historical replay is preserved as `replay_home_advance_historical.py`.

## Candidate correction and regression evidence

The candidate recognizes only a long native post-body caption crossing the exact unchanged feed-top edge.
Matching text, horizontal bounds, viewport, overlays, dimensions, and module ownership are required.
The caption bottom must move consistently with exactly one independent intact native media anchor in the same body.
Clipping alone never establishes movement, and the eight-attempt and 32-gesture bounds remain unchanged.
Ambiguous modules, conflicting owners, hidden or missing evidence, short captions, media/caption reflow, edge mismatch, and viewport/overlay drift refuse.
Existing tray recognition, gesture exclusions, post attribution, and account/version/foreground/lifecycle guards remain unchanged.

Twelve anonymized fixtures preserve native tree, geometry, and all non-text attributes; the recorded sequence ends without a successor.
The initial regression run produced two failures and thirteen passes.
All fifteen new cases and 92 related checks now pass.
Both full and minimal raw `--verify-edge` modes pass twice, reaching the end of native evidence without inventing successor credit.

The ordinary `home_body_edge_validation.py` runner requires six public Home successors within the existing 480/600-second deadlines.
It preserves source/runner hashes, locks/reservations, canonical account checks, pin/foreground guards, cancellation, cleanup, and both Gboard checks.
It performs no social mutation or screenshot capture and records each advance's source, successor, and event/read boundaries.
Exact caption-edge acceptance requires a separate native trace audit; ordinary success alone cannot provide it.
Both review axes, final compatibility suites, repository gates/builds, ordinary native acceptance, and a fresh three-hour soak remain pending.

All 322 fixture hashes and twelve new raw provenance hashes passed, with lint, format, layout, and whitespace checks.
Sequential build session `33990` completed and was polled: each runtime verified 76 wheel and 80 sdist source/asset files.
Compatibility sessions `87054` (Python 3.10) and `79956` (Python 3.14) are active.
Logs: `tests/smoke/facebook/release-gates-body-edge/`.
Standards review cleared production and the ordinary runner without findings.
Production navigation SHA256: `17b2a6a0f38bbbc98d8bf99036f80dfb8c61e9ad050c31aadf86fd83664a8f53`.
Runner SHA256: `15ac8b6dcd30e9186898c092864ed15e8946d6d639afe0e78c71db7efca8ae8f`.

## Broader-suite correction

The initial full compatibility runs exposed forty existing refusal regressions in feedback/promotion checks.
The first candidate could establish clipped-body movement even when other previously recognized feedback or recommendation evidence became invalid or changed.
The candidate is now restricted to a reference with exactly one navigation module: a caption/media body with exactly two spans, and one matching two-span body afterward.
This preserves the existing feedback/promotion refusal tests unchanged while allowing the captured Reels tray to emerge afterward.
All 162 targeted checks now pass, including both affected files.
Compatibility sessions `87054` and `79956` were interrupted and polled as superseded.
Build session `33990` is superseded by this correction.
Both review axes are rechecking the final boundary; final suites and builds will be refreshed.

Both final review axes cleared navigation SHA256 `4cd375ba72096810648dc7064a2fa2e7d61ca93aadd07a0521528b0903310b06` without remaining findings.
The ordinary runner remains unchanged and cleared at SHA256 `15ac8b6dcd30e9186898c092864ed15e8946d6d639afe0e78c71db7efca8ae8f`.
Final compatibility sessions `99080` (Python 3.10) and `14655` (Python 3.14), and sequential build session `34003`, are active.
No phone operation is active.

## Final release gates

Final compatibility sessions `99080` and `14655` completed and were polled.
Python 3.10 passed 5,556 tests with six skips in 587.58 seconds; Python 3.14 passed the same counts in 493.12 seconds.
Final sequential build session `34003` completed and was polled; each runtime verified 76 wheel and 80 sdist source/asset files.
Both final review axes, all 322 fixture hashes/provenance, lint/format/layout, and whitespace checks passed.
The final source and runner hashes match the reviewed values above.
No production change followed these checks.
Ordinary native Home acceptance is next; no phone operation is active.

## Ordinary native acceptance and fresh soak

Production correction committed as `c4cb66c8e772ebd86d2657f9b3405448f9bfbc2c`.
Ordinary acceptance session `93930` completed and was polled: six verified Home successors in 128.053 seconds.
Output: `home-body-edge-validation-1795887857471601877`.
All 49 recorded-commit/current source hashes, unchanged runner hash, 98 pin checks, checked cleanup, and both Gboard checks passed.
No screenshots or social mutations occurred.
The separate body-edge trace audit found no exact caption-edge target, so exact-layout physical acceptance remains uncredited.
Ordinary Home acceptance does not close that coverage gap.

The saved Settings-exit audit initially assumed Home chrome appeared immediately after the Home tab.
This trace returned through feed and one checked toolbar-return scroll, then stable Home.
The offline audit now retains that supported intermediate step and passed settings/profile/final-Home frames 37/41/73.
No production or runner change was needed.

Fresh 10,800-second mixed soak session `83595` is active on recorded revision `c4cb66c8e772ebd86d2657f9b3405448f9bfbc2c`.
Output: `soak-back-diagnostic-1795888053198392148`.
Runner SHA256 remains `1b07f6d13f0b7cc3ca832bf8b39086e9e352d5b62ac886a4744db9f2b528db63`.
The runner owns the phone; no concurrent phone operations.
Prior failed durations cannot contribute; duration alone cannot satisfy coverage.

# Facebook clipped menu tail

Baseline documentation checkpoint: `5616f412495bdb3bf9c287c4b2752363e3ab7fd5`.
Production baseline: `7056c5a0c5930ac57a876ccee45d8e7e800af32a`.
Committed correction: `401ae3ab430bd0330f10dcea7f46af83b3cffdda`.
The user authorized the continuing repair, bounded validation, and three-hour soak loop.
Publication and merge remain separate.
Preserve the unrelated X edit with SHA256 `2f73230bb25776e3d8ee3dc7977f9d92cef5d728953d22200e52e6574e69b319`.
Do not load saved screenshots into the conversation.

## Completed soak and reproduction

Session `31411` completed and was polled: failed with `The selected post menu changed before the action.`
Output: `soak-1795854023669650326`.
The unchanged runner verified 44 Reel and 24 Home advances, 66 opaque links, comments, profile inspection, one caption expansion, video, and a source-bound Home image crop.
The last saved progress checkpoint was 3312.758 seconds, not exact failure duration.
All 47 recorded-commit and then-current source hashes, saved runner hash, and 2,816 pin checks passed.
Checked cleanup and Gboard restoration passed; Like, Save, and Follow restored their initial off states and no mutation remains pending.
All 86 saved PNGs remain unreviewed; no screenshot was unavailable.
One Home caption had no safe expansion target and remained unavailable after explicit recovery.
No full-width-link target, Search transition, or three-hour completion occurred.
The saved `audit.json` preserves the completed integrity and lifecycle audit.

`replay_menu_motion.py` in the raw directory reproduced the failure twice through public Browser and real Phone/backend using simulated transport.
Native frames 8133, 8137, and 8141 establish source selection; 8165 precedes the menu tap; 8169 and 8173 are the consecutive menu frames.
One source-menu tap occurred, with no menu action before refusal and browsing invalidation.
All complete menu rows translate upward by 159 pixels.
The final More options button starts clipped at the native viewport bottom, without its child label; it becomes a complete row with a matching passive label.
Control labels and selected states remain unchanged.
Removing only the new child label still fails the old comparator; also normalizing the clipped height isolates the exact readiness mismatch.

## Candidate correction

A pure menu-tail reader recognizes the captured native six-control photo menu, its passive group/padding, native enabled/visible ancestry, and its final button at the viewport edge.
The readiness comparison permits only upward translation of the unchanged complete prefix and exposure of the owned matching final label.
It retains the eight-read budget and requires three clear stable samples followed by the existing final target refresh.
Persistent clipping receives no menu input.
Changed labels, state, ownership, horizontal geometry, row sizes, prefix movement, overlays, and clipboard evidence remain refused after menu establishment.
An unsupported initial screen remains subject to the existing bounded menu-acquisition wait.
Source verification, account/version guards, deadlines, cancellation, and mutation behavior remain unchanged.

Two anonymized native menu fixtures preserve geometry, tree structure, and all non-text attributes; only SystemUI notification text changes.
The public clipped-to-clear and persistent-clipping cases both failed before the correction.
The original raw replay now passes twice; its expanded menu, receipt, and return continuation are simulated and grant no physical acceptance credit.
All 145 targeted menu-tail, menu-readiness, label-readiness, and overlay regressions pass.
The first Spec review found loss of tail ownership during subsequent settling/final refresh; six additional public regressions failed before the follow-up correction and now pass.
Both final production review axes and both bounded-runner review axes cleared the final candidate.
All 295 fixture hashes, privacy/provenance checks, lint, format, layout, and whitespace checks passed.
Sequential build session `78138` completed and was polled: both runtimes verified 75 wheel and 79 source-distribution files.
Earlier full-suite sessions `79271` and `7887` were deliberately terminated and polled after the review-driven change; they receive no final-candidate validation credit.
Final Python 3.10 session `52933` completed and was polled: 5,431 passed, six skipped in 560.59 seconds.
Final Python 3.14 session `37060` completed and was polled: 5,431 passed, six skipped in 475.03 seconds.
Logs: `tests/smoke/facebook/release-gates-menu-tail/`.
Bounded runner: `tests/smoke/facebook/menu_tail_validation.py`, SHA256 `8371c0b2b596b9e51a73b97fd9aa22e40e991739af1e325156ebd92c55fa4947`.
It requires four Home Copy-link original-source returns and four verified successors, with 480-second operations inside 600-second ownership, checked cleanup, and both Gboard checks.
It uses no screenshots or social mutations; exact clipping acceptance remains false until the actual native frames are independently audited.
All automated gates and final reviews passed.
Bounded native session `95310` completed and was polled: passed on `401ae3ab` in 213.695 seconds before checked cleanup.
Output: `menu-tail-validation-1795858644728575598`.
All four Home Copy-link original-source returns and four successors passed.
All 48 recorded-commit/current source hashes, saved runner hash, 159 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.
The saved `audit.json` identifies sixteen complete-tail frames and no clipped-tail frame.
Ordinary menu/link acceptance passed; exact native clipping clearance remains uncredited.
The authorized mixed soak can resume on unchanged production, retaining every duration and feature requirement.

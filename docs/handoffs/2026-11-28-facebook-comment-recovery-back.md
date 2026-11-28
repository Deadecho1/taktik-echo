# Facebook rejected Back after unsupported comment scrolling

Production revision: `2e247d6d05baba2de597b8d622c1fdd3dbd44b68`.
Documentation checkpoint: `6867b39ab86adcdcf982d20fda1c111c5febe7b7`.
The user authorized the continuing validation and repair loop.
Preserve the unrelated X edit, keep publication and merge separate, and do not load screenshots into the conversation.

## Completed soak

Session `30894` completed and was polled: failed.
Output: `soak-1795867934144064678`.
The unchanged runner retains SHA256 `92fd1eb55f37955641729f61e162ab8097cd765cb23d176f5188e3b51893f007`.
Save restored its original off state; Follow was unavailable without mutation and triggered explicit recovery.
Comment inspection then opened a native sheet but refused scrolling with `No native scroll region excludes Facebook controls.`
The runner recorded that inspection as unavailable and called public recovery.
Launch retained the comments sheet; the subsequent Back returned UNCERTAIN with `press: Device rejected the operation.`
No post-Back native hierarchy was recorded before cleanup, so whether the press took effect remains unknown.
No Back retry, comment-report credit, or recovery credit occurred.
Last saved progress was 123.766 seconds, not exact failure duration; no advance or link completed.
All 49 recorded-commit/current source hashes, runner hash, 142 pin checks, checked cleanup, and both Gboard checks passed.
No social mutation remains pending; one PNG remains unopened.

## Reproduction and diagnostic

Command: `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak-1795867934144064678/replay_recovery_back.py`.
The public Browser and real Phone/backend replay reproduced twice for both simulated applied and unapplied Back outcomes.
Native frame 432 supplies the selected Reel, 436 the initial comments sheet, and 440 the sheet retained after launch.
Only account startup and transport are simulated; the replay establishes refusal, not the physical transport cause or post-Back state.
It verifies one comment tap, no scroll gesture, unsupported inspection, one rejected recovery Back, invalid browsing, and checked cleanup.

The ranked diagnostic possibilities are a retained sheet rejecting Back, an applied press with a rejected acknowledgement, and a transient sheet state during recovery.
The new `tests/smoke/facebook/comments_recovery_diagnostic.py` extends the previously reviewed comments diagnostic to eight bounded cycles within unchanged 480-second operations and 600-second ownership.
It distinguishes original-source comment returns from explicit account-verified recovery after the exact unsupported-scroll error.
On the exact uncertain Back from either path, it records up to eight guarded native samples without further navigation input and rethrows the original failure.
No social mutations, screenshots, retries, or production overrides are used; coverage credit remains false.
Standards: no findings; Spec: no findings.
Both axes reviewed SHA256 `0b77f69c17ea8e6ab2a91d6ad067fdb5d35716dcb7b22b4233f4b527b53c69b0` before native execution.
Session `63700` completed and was polled: eight ordinary comment returns and eight successors passed in 180.678 seconds.
Output: `comments-recovery-diagnostic-1795868249315663545`.
No unsupported-scroll recovery or rejected-Back branch occurred, so diagnostic coverage remains false.
All 49 recorded-commit/current source hashes, runner hash, 253 pin checks, checked cleanup, and both Gboard checks passed without screenshots or social mutations.

The candidate `soak_back_diagnostic.py` preserves every operation, coverage requirement, restoration assertion, and deadline from the unchanged soak.
Its capture-session wrapper adds at most eight guarded native reads after an exact uncertain Back before cleanup, then rethrows the original failure.
The output label and diagnostic flag distinguish the runner; no production override or retry is introduced.
Standards: no findings; Spec: no findings.
Both axes reviewed SHA256 `1b07f6d13f0b7cc3ca832bf8b39086e9e352d5b62ac886a4744db9f2b528db63` before native execution.
Independent offline wrapper checks passed Facebook/launcher sampling, unrelated failures, interruption, cleanup ordering, and original-error preservation.
No production correction or three-hour completion is claimed.

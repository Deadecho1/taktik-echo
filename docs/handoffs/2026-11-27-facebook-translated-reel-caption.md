# Translated Reel short-caption expansion

Base revision: `f8497178`; production before this candidate: `8c918a47`.
Facebook pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete.
No phone run is active and no social mutation remains pending.
Do not load saved screenshots into the conversation.

## Native failure and reproduction

Mixed soak `soak-1795776701695022291` stopped after three Reel advances with `Native Reel caption expansion was not verified.`
Its last successful checkpoint was 484.428 seconds, not exact failure duration.
All 45 source hashes, runner hash, 488 version checks, checked cleanup, and Gboard restoration passed.
Save, Follow, and Like returned to their initial off states; the pending-mutation field is null.
An uncertain Back acknowledgement occurred during Follow handling; subsequent native checks established the completed round trip and restoration.
No protected screenshot was unavailable; thirteen saved PNGs remain unreviewed.
The three-hour duration and full coverage did not complete.

The local public Browser/real Phone replay uses native source frame 1370 and post-tap frame 1374 with synthetic account startup only.
It reproduced the exact refusal twice in under a second, after one caption tap and no feed gestures.
Command: `/tmp/facebook-py314/bin/python tests/smoke/facebook/soak-1795776701695022291/replay_caption_expansion.py`.
The initial output was `REPRODUCED: native caption expansion refusal after one tap`, followed by the same `FacebookError`.
The scenario is minimized to the two caption frames and required public account startup.

## Diagnosis

The initial ranked hypotheses were delayed native update, a short caption with no expansion outcome, or a target tap without the expected change.
The captured post-tap frame rules out the missing immediate update: the parent top moves upward by 79 pixels while its bottom stays fixed, and a native `2 weeks ago` date appears.
The caption button remains 54 pixels high.
The same parent contains an unchanged `Translated with Meta AI` button with one `Translated with AI` child, both below the caption/date.
The existing metadata reader only recognized caption plus optional date, so it returned no caption details for either frame.
The existing date-reveal expansion check therefore could not verify the native result.
No additional phone diagnostic is needed to establish this parser mismatch.

## Candidate and regression

The candidate recognizes the exact captured translation button and one native text child as optional caption metadata.
It requires correct package, roles, labels, clickability, enabled/visible state, complete containment, ordering below the caption/date, and no unknown siblings or descendants.
Date-based expansion retains source identity and parent growth checks and additionally requires unchanged translation control and child geometry.
Caption completeness remains unknown, and the date/translation text never becomes authored caption text or long-caption credit.
No extra input, retry, readiness loop, or broad geometry exception is introduced.

Two anonymized native fixtures preserve windows, structure, geometry, and all non-text attributes, with fixture and raw-source hashes.
Four new tests failed before correction; twenty-two refusal cases already passed.
The 110-test related selection and original native public replay pass after correction.
The twenty-six new cases are consolidated into `test_reel_captions.py` to preserve the repository's test-folder file ceiling.
Both final production review axes cleared.
Independent Spec passed 86 related checks plus ten additional refusals; Standards passed 69 caption/inspection checks and verified fixture privacy/provenance.
Both independently passed the original replay.

## Release gates and bounded native runner

Python 3.10 passed 5,273 tests with six skips in 548.22 seconds; Python 3.14 passed 5,273 tests with six skips in 461.15 seconds.
Both sequential builds verified 72 wheel and 76 source-distribution files per runtime.
All 279 fixture hashes, lint, formatting, layout, and whitespace checks passed.
The local `translated_caption_validation.py` permits at most twelve seeking Reel advances and one target successor within 480-second operations and a 600-second owned session.
It requires native short-caption date reveal with unchanged caption height, translation geometry, source, and parent bottom, followed by Copy link/source return and a verified successor.
The first runner review found that eligibility and later observation alone could falsely credit the new branch if the immediate tap frames differed.
The corrected runner pairs captured native XML and size reads immediately before and after its single caption tap and verifies the actual tap geometry.
Both final runner reviews cleared SHA256 `73930339c70a15ddacd6acf7b5eef1ff59a106c47ff0e43fc87761b2d8e15731`.
Spec passed the native baseline, nineteen adversarial evidence cases, and fourteen lifecycle scenarios; Standards passed eighteen helper/operation and eight finalization scenarios.
Account/device locks, reservation checks, exact pin, foreground checks, deadlines, cancellation, checked cleanup, and Gboard restoration remain required.
The runner takes no screenshots and performs no social mutations.
Commit the scoped repair after all automated gates and reviews pass, then run the bounded native check before restarting the authorized three-hour mixed soak.
Every explicit soak coverage requirement, including native Reel Photo advancement and source-bound image capture, remains unchanged.
Publication and merge remain separate actions.

## Committed repair and native acceptance

The repair is committed as `e6c1da11bac9733eaa18ab6d58949f26a4101190`.
The first bounded run, `translated-caption-validation-1795788800957187258`, found no eligible target in twelve advances and receives no repaired-action credit.
The second run, `translated-caption-validation-1795788963291922170`, passed in 118.550 seconds with nine seeking advances, the repaired native date reveal, opaque Copy link/source return, and one target successor.
Native frames `read-00305-hierarchy.xml` and `read-00309-hierarchy.xml` preserve the source and translation geometry while revealing a date with 79-pixel upward parent growth and unchanged 54-pixel caption height.
All 45 source hashes, runner hash, 178 pin checks, checked cleanup, and both final Gboard checks passed.
Neither run took screenshots or performed social mutations.
The current repaired-action prerequisite is satisfied; the three-hour mixed soak remains required with every explicit coverage requirement retained.

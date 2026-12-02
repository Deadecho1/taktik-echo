# Uncertain Back during Facebook account recovery

Production revision: `b842d386`; validation HEAD: `d5bd5c06`.
Pin: `587.0.0.39.55` / `707414324`.
Milestone 7 remains incomplete.

## Native failure and reproduction

Bounded run `home-release-validation-1795765711903405810` verified one Copy link/source return, then correctly classified an empty native detail caption as Unsupported.
Public recovery attempted Back and received `InteractionError: press: Device rejected the operation.`
The Back transport acknowledgement is uncertain.
No post-Back hierarchy was captured, and no completed advancement checkpoint exists.
All 45 source hashes, runner hash, and 46 pin checks matched; cleanup/Gboard passed without screenshots or social mutations.

`replay_recovery_back.py` in that run drives the public Browser through the real Phone/backend with simulated transport.
It reproduces the same Unsupported classification followed by one uncertain recovery Back, invalidation, and no retry.
It does not invent a successful post-Back transition.

## Read-only follow-up

Both Standards and Spec reviews cleared `recovery_back_probe.py` for a 90-second, eight-sample diagnostic session.
After guarded launch, it performs only XML reads, preserves ownership, reservations, pin, foreground, cancellation, deadlines, and checked cleanup, and grants no coverage credit.
Its reference requires a unique observable Home/feed post matching both captured content and navigation keys.

Probe `recovery-back-probe-1795766018504353029` refused on its first sample.
Facebook Home contained a different author, content key, and navigation key.
All 45 source hashes, runner hash, and four pin checks matched; cleanup/Gboard passed with no screenshots, content input, or social mutations.
This state after a new launch cannot establish whether the previous Back succeeded, occurrence continuity, account revalidation, or source return.
No production relaxation is justified by this evidence.

The failed runs remain failed.
Continued bounded validation is authorized on the unchanged reviewed implementation, with all existing coverage requirements and lifecycle guards.
If the uncertain acknowledgement recurs, capture fresh guarded XML before cleanup without repeating Back to distinguish the resulting native state.
The three-hour mixed soak has not restarted.

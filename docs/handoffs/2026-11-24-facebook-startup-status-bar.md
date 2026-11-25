# Facebook startup status-bar geometry

The approved Pixel 4a reconnected after the user requested another attempt.
Candidate base: `5ed4a4fc`.
App pin remains `com.facebook.katana` `587.0.0.39.55` / `707414324`.

App-restart validation `home-guard-validation-1795551317888422097` stopped before account taps with `Cannot return to Home from unsupported`.
Cleanup and Gboard restoration passed, without social mutations.
The raw first hierarchy includes a direct native `android:id/statusBarBackground` sibling whose top follows the app window's 22-pixel launch offset.
The computed content viewport overlapped that background, so the existing reader classified it as an unrecognized same-window overlay.

Reproduce the original refusal with `/tmp/facebook-py310/bin/python tests/smoke/facebook/home-guard-validation-1795551317888422097/replay_startup.py` on the committed base.
It exercises the public Browser and real Phone/backend with simulated transport and produces zero taps or gestures before invalidating browsing.
A diagnostic copy removing only the status-bar background reads as loading Home with no posts or navigation modules.

Read-only restart probe `startup-status-bar-1795551424180830004` captured sixteen consecutive frames.
Its first frame was unloaded Home; later reads exposed a loaded post.
The shifted status-bar background did not recur, so these captures do not prove its physical clearing sequence.
Cleanup and keyboard restoration passed without social mutations; two screenshots remain unreviewed.

The candidate recognizes only one direct-window, native, enabled, visible, noninteractive leaf View with the standard status-bar background ID and full-width top geometry.
It trims the content viewport below that background before existing overlay and layout interpretation.
Malformed, duplicate, nested, interactive, hidden, foreign, and oversized lookalikes remain unsupported, as do additional app-content overlays.
No generic unsupported-startup wait is introduced.
Loaded Home, three equal snapshots, canonical account verification, foreground, version, cancellation, and deadline checks remain required.

The initial 27-test suite had ten failures before the fix.
The expanded focused suite passes 93 tests.
Positive public startup tests explicitly append a separately captured loaded Home fixture; this clearing order is synthetic.
A permanently unloaded frame refuses within the existing limit and grants no post credit.

The startup repair is complete at `28e8cf49`.
Both independent reviews cleared, Python 3.10/3.14 each passed 4,676 compatibility tests with six skips, and both distribution builds passed.
Native run `home-guard-validation-1795551823100967310` passed app restart and canonical account startup, then stopped separately at Suggested Pages.
The [suggestion-traversal repair](2026-11-24-facebook-suggestion-traversal.md) records that follow-up and its later native evidence.
The older seven-advance native Home feed stall remains a separate unresolved boundary until fresh browsing demonstrates otherwise.
No images have been viewed, and no full three-hour mixed soak has completed.

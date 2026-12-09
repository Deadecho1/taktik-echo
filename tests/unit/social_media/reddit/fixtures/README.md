# Reddit native XML fixtures

These hierarchies were captured from Reddit `2026.48.2` (`2648040`) on a Galaxy A06 (SM-A065F), Android 16, 720 x 1600, three-button navigation, English (United States).
`manifest.json` pins the build, the launcher activity the phone reported, the screen size, and for each fixture the hash of its raw capture and of the anonymized file.
The raw captures and their screenshots stay in ignored local storage, under `tests/smoke/reddit-plan/1-foundation/` in the main checkout: `capture-01/` for the two Home captures of 2026-12-07, `run-03/` for the loading capture of 2026-12-08.

Every text value was anonymized by hand and read value by value before it entered the repository:

- the account name is replaced by `fixture_account`;
- each community name is replaced by `fixture_sub_one`, `fixture_sub_two` or `fixture_sub_three`, the same name in both captures;
- each post title and body is replaced by fixture text of similar length that keeps its punctuation, and the body keeps the trailing `– the ` where the feed cut the preview;
- the status bar clock reads `12:00`, and the status bar notification icons are removed;
- app labels, counts, ages and every node, class, resource ID and bound are kept as captured.

Substituted text does not establish what fits on the screen, because only the geometry is native.

The fixtures cover milestone 1 of the [Reddit plan](../../../../../docs/reddit-plan.md):

- `home.xml`: Home right after the app was opened, with its top bar, a text post, the head of a video post, and the bottom navigation.
- `home-scrolled.xml`: the same Home after one upward swipe, where the top bar and the bottom navigation have scrolled away, the video post is in full view, and an image post starts below it.
- `home-loading.xml`: Home of a freshly started app on a phone without internet, where the top bar, the For You and Following tabs and the bottom navigation are shown, the feed is not, and `Loading…` stands in its place; it holds no account, community or post text to replace.

What the captures showed about the hierarchy:

- Reddit is Jetpack Compose, and the plain hierarchy exposes its test tags as resource IDs, for example `post_unit`, `post_header`, `post_join_button`, `post_overflow`, `feed_lazy_column` and `bottom_nav_button`.
- A post's visible title, body, score and comment count are not separate text nodes: they are merged into one content description on the post, of the form `From <community>, Posted <age>, <title>, <body>, <score> upvotes, <comments> comments, Reposted <n> times`.
- The screen-reader hierarchy of the same Home screen holds the same nodes and values as the plain one, in a different window order, so it is not kept as a separate fixture.

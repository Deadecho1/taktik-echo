# Reddit native XML fixtures

These hierarchies were captured from Reddit `2026.48.2` (`2648040`) on a Galaxy A06 (SM-A065F), Android 16, 720 x 1600, three-button navigation, English (United States).
`manifest.json` pins the build, the launcher activity the phone reported, the screen size, and for each fixture the hash of its raw capture and of the anonymized file.
The raw captures and their screenshots stay in ignored local storage in the main checkout, under the `source` path the manifest names for each fixture:

- `tests/smoke/reddit-plan/1-foundation/`: `capture-01/` for the two Home captures of 2026-12-07, `run-03/` for the loading capture of 2026-12-08;
- `tests/smoke/reddit-plan/2-home/`: the milestone 2 captures of 2026-12-09, `capture-01/` to `capture-10/`.

Every text value of the milestone 1 captures was anonymized by hand and read value by value before it entered the repository:

- the account name is replaced by `fixture_account`;
- each community name is replaced by `fixture_sub_one`, `fixture_sub_two` or `fixture_sub_three`, the same name in both captures;
- each post title and body is replaced by fixture text of similar length that keeps its punctuation, and the body keeps the trailing `– the ` where the feed cut the preview;
- the status bar clock reads `12:00`, and the status bar notification icons are removed;
- app labels, counts, ages and every node, class, resource ID and bound are kept as captured.

Substituted text does not establish what fits on the screen, because only the geometry is native.

The milestone 2 captures were anonymized by a local script that stops on any value nobody reviewed, and every resulting value was then read before it entered the repository:

- the account name is replaced by `fixture_account`, and the two post authors that show by `fixture_author_one` and `fixture_author_two`;
- each community name is replaced by `fixture_sub_` and a number, the same number in every capture, and the advertiser of the promoted post by `fixture_brand_01`;
- every word of a post title, a post body, a community description, an interactive post and the inbox rows is replaced by a made-up word of the same length and the same capital, the same word every time;
- so every title and body keeps its length, its digits, its punctuation and its `, ` separators, which the reader uses to tell the title from the body;
- the status bar clock reads `12:00`, and the status bar notification icons are removed;
- app labels, counts, ages, the featured games of the community menu, and every node, class, resource ID and bound are kept as captured.

The fixtures of milestone 1 of the [Reddit plan](../../../../../docs/reddit-plan.md):

- `home.xml`: Home right after the app was opened, with its top bar, a text post, the head of a video post, and the bottom navigation.
- `home-scrolled.xml`: the same Home after one upward swipe, where the top bar and the bottom navigation have scrolled away, the video post is in full view, and an image post starts below it.
- `home-loading.xml`: Home of a freshly started app on a phone without internet, where the top bar, the For You and Following tabs and the bottom navigation are shown, the feed is not, and `Loading…` stands in its place; it holds no account, community or post text to replace.

The fixtures of milestone 2, all of the For You feed in the layout of 2026-12-09, with For You and Following tabs:

- `home-tabs.xml`: Home right after the app was opened, with an image post, then an interactive app post.
- `feed-app-post.xml`, `feed-promoted.xml`, `feed-after-promoted.xml` and `feed-body.xml` follow `home-tabs.xml` in feed order, one upward swipe apart: the app post, then a short text post, a promoted post, a text post with a comma in its title, and a text post whose body the feed cut.
- `feed-before-communities.xml`, `feed-communities.xml` and `feed-after-communities.xml`: a video post, then the Suggested communities module, then an image post.
- `feed-full-body.xml`: a text post whose whole body is shown, with commas in its title and its body.
- `feed-truncated-body.xml`: a text post whose body the feed cut.
- `feed-gallery.xml`: an image gallery post.
- `feed-video.xml`: video posts and a text post marked as translatable.
- `feed-bars.xml`: Home in the middle of the feed after a downward swipe brought the top bar and the bottom navigation back.
- `feed-after-back.xml`: Home in the middle of the feed after Back closed a full-screen video, with both bars hidden.
- `profile.xml`: the own profile that the You tab opens, which names the account as `u/<name>`.
- `following.xml`: the Following tab of an account that joined no community, with its community recommendations.
- `community-menu.xml`: the community menu drawer open over Home.
- `inbox.xml`: the Inbox tab.
- `video-player.xml`: the full-screen video player that a tap on a video post opens.

What the captures showed about the hierarchy:

- Reddit is Jetpack Compose, and the plain hierarchy exposes its test tags as resource IDs, for example `post_unit`, `post_header`, `post_join_button`, `post_overflow`, `feed_lazy_column` and `bottom_nav_button`.
- A post's visible title, body, score and comment count are not separate text nodes: they are merged into one content description on the post, of the form `From <community>, Posted <age>, <title>, <body>, <score> upvotes, <comments> comments, Reposted <n> times`.
- The screen-reader hierarchy of the same Home screen holds the same nodes and values as the plain one, in a different window order, so it is not kept as a separate fixture.
- On 2026-12-09 the post header of a regular post has no test tag; only promoted posts still tag `post_header` and `post_overflow`.
- A post's description holds at most the first 300 characters of its body, so a body of exactly 300 characters is cut, and the title is the text before it.
- The description gives the score in full and the age in words, such as `24526 upvotes` and `Posted 6 days ago`, where the screen shows `24.5k` and `6d`.
- Promoted posts are `promoted_post_unit`, interactive app posts hold `post_dev_platform_custom_post`, and the Suggested communities module is `communities_grid`.
- A post cut by the top edge keeps its description, but its first child then starts at the description's own top, while a post that starts on screen has its header below that top.


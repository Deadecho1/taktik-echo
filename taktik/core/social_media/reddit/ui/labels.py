"""Every English label the Reddit readers match, so that another language is an addition."""

import re

HOME = "Home"
YOU = "You"
FOR_YOU = "For You"
ACCOUNT_PREFIX = "u/"

# A post's visible text is merged into one content description, in this order. The title and the
# body are separated by a plain ", " that the title or the body may also hold, so they are split
# by the post reader, not here.
POST_DESCRIPTION = re.compile(
    r"From (?P<community>[^,]+), Posted (?P<age>[^,]+), "
    r"(?P<translated>Translations available, )?"
    r"(?P<text>.*?)"
    r"(?:, (?P<media>Video|Image gallery))?"
    r", (?P<score_label>(?P<score>\d+) upvotes?), (?P<comments>\d+) comments?"
    r"(?:, Reposted (?P<reposts>\d+) times?)?",
    re.DOTALL,
)
DESCRIBED_MEDIA = {"Video": "video", "Image gallery": "album"}

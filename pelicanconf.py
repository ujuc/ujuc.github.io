from pendulum import today

AUTHOR = "ujuc"
SITENAME = "잘 밤에 쓸데없는 생각하기"
SITESUBTITLE = "Anythink, Everythink!"
SITEURL = "https://ujuc.github.io"
START_YEAR = 2012
END_YEAR = today(tz="Asia/Seoul").year

USER_LOGO_URL = "img/logo.jpg"

PATH = "content"

TIMEZONE = "Asia/Seoul"

DEFAULT_LANG = "ko"
DEFAULT_DATE_FORMAT = "%y. %m. %d."

LOAD_CONTENT_CACHE = False

# Feed generation is usually not desired when developing
FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
CATEGORY_FEED_RSS = None
TRANSLATION_FEED_ATOM = None
TRANSLATION_FEED_RSS = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

ARTICLE_PATHS = ["blog"]
ARTICLE_URL = "{date:%Y}/{date:%m}/{date:%d}/{slug}/"
ARTICLE_SAVE_AS = "{date:%Y}/{date:%m}/{date:%d}/{slug}/index.html"

# Period archives (targets of pelican-seo breadcrumb URLs)
YEAR_ARCHIVE_URL = "{date:%Y}/"
YEAR_ARCHIVE_SAVE_AS = "{date:%Y}/index.html"
MONTH_ARCHIVE_URL = "{date:%Y}/{date:%m}/"
MONTH_ARCHIVE_SAVE_AS = "{date:%Y}/{date:%m}/index.html"
DAY_ARCHIVE_URL = "{date:%Y}/{date:%m}/{date:%d}/"
DAY_ARCHIVE_SAVE_AS = "{date:%Y}/{date:%m}/{date:%d}/index.html"

PAGE_PATHS = ["pages"]
PAGE_URL = "{category}/{slug}/"
PAGE_SAVE_AS = "{category}/{slug}/index.html"

DIRECT_TEMPLATES = ["index", "tags", "categories", "archives"]

# Single-author blog: no author pages
AUTHOR_SAVE_AS = ""

MENU = (
    ("Blog", "/", "inbox"),
    ("Archive", "/archives.html", "archive"),
    ("Tags", "/tags.html", "tags"),
    ("Categories", "/categories.html", "folder-open"),
)

PAGE_MENU = (
    # ("Pages", "/pages.html", "newspaper"),
    (
        "TIL",
        "https://github.com/ujuc/til",
        "pen-to-square",
    ),
)

TWITTER_USERNAME = "ujuc"

SOCIAL = (
    ("Github", "https://github.com/ujuc", "github"),
    ("X", "https://x.com/ujuc", "x-twitter"),
)

DEFAULT_PAGINATION = 5
STATIC_PATHS = ["img", "misc"]
EXTRA_PATH_METADATA = {
    "img/favicon.ico": {"path": "favicon.ico"},
    "img/apple-touch-icon.png": {"path": "apple-touch-icon.png"},
}

# Uncomment following line if you want document-relative URLs when developing
RELATIVE_URLS: bool = True
THEME = "clean/"

# markdwon toc
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.extra": {},
        "markdown.extensions.admonition": {},
        "markdown.extensions.codehilite": {"css_class": "highlight"},
        "markdown.extensions.meta": {},
        "markdown.extensions.nl2br": {},
        "markdown.extensions.sane_lists": {},
        "markdown.extensions.smarty": {},
        "markdown.extensions.toc": {},
        "markdown.extensions.wikilinks": {},
        "markdown_mermaidjs": {},
    },
    "output_format": "html5",
    "tab_length": 2,
}

# Plugins
PLUGIN_PATHS = []

PLUGINS = ["seo", "sitemap"]

# Sitemap: skip tag listings and pagination pages (hidden pages are skipped by the plugin)
SITEMAP = {
    "format": "xml",
    "exclude": ["^tag/", r"^index\d+\.html$", r"^category/.*\d+\.html$"],
}

# SEO
SEO_REPORT = False
SEO_ENHANCER = True
SEO_ENHANCER_OPEN_GRAPH = False
SEO_ENHANCER_TWITTER_CARDS = False

# This file is only used if you use `make publish` or
# explicitly specify it as your config file.

from pelicanconf import *

SITEURL = "https://ujuc.github.io"
RELATIVE_URLS = False
SEO_ENHANCER_SITEMAP_URL = SITEURL + "/sitemap.xml"

FEED_MAX_ITEMS = 10
FEED_ALL_RSS = "feeds/rss.xml"

RSS_FEED_SUMMARY_ONLY = True
FEED_APPEND_REF = True

DELETE_OUTPUT_DIRECTORY = True

# Following items are often useful when publishing

GOOGLE_ANALYTICS = "G-X9EBSXCBTS"
GOOGLE_ADSENSE = "ca-pub-1014314833699403"

# Comment Services
GISCUS = True
REPO_NAME = "ujuc/ujuc.github.io"
REPO_ID = "MDEwOlJlcG9zaXRvcnkzMzA2MTA2NQ=="
GISCUS_CATEGORY = "General"
GISCUS_CATEGORY_ID = "MDE4OkRpc2N1c3Npb25DYXRlZ29yeTMyMDM5MjEy"

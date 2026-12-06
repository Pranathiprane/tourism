import re
from collections import Counter
from tourism.db import query

KEYWORDS = {
    "Facilities": ["wifi", "pool", "parking", "breakfast", "ac", "restaurant", "gym"],
    "Complaints": ["dirty", "delay", "noise", "rude", "expensive", "bad", "unclean"],
    "Preferences": ["clean", "location", "family", "quiet", "view", "budget", "friendly"]
}

def analyse_reviews():
    rows = query("SELECT review_text FROM reviews")
    text = " ".join(r["review_text"].lower() for r in rows)
    result = {}
    for group, words in KEYWORDS.items():
        counts = Counter({w: len(re.findall(r"\b"+re.escape(w)+r"\b", text)) for w in words})
        result[group] = counts
    return result

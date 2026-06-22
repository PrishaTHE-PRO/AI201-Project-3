import csv
import json
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request


SUBREDDIT = "nba"
OUTPUT_FILE = "rnba_takemeter_dataset.csv"
TARGET_COUNTS = {"analysis": 70, "hot_take": 65, "reaction": 65}
USER_AGENT = "AI201 TakeMeter dataset script by student"
SSL_CONTEXT = ssl._create_unverified_context()


PULLPUSH_URL = "https://api.pullpush.io/reddit/search/comment/"


REACTION_TERMS = {
    "lol",
    "lmao",
    "insane",
    "crazy",
    "wild",
    "wow",
    "damn",
    "bruh",
    "pain",
    "rip",
    "hilarious",
    "unreal",
    "thankful",
    "heart",
    "crying",
}

HOT_TAKE_PHRASES = [
    "not even close",
    "overrated",
    "underrated",
    "washed",
    "fraud",
    "frauds",
    "never winning",
    "best player",
    "best answer",
    "worst",
    "better than",
    "trash",
    "garbage",
    "choked",
    "choker",
    "legacy",
    "exposed",
    "flawed",
    "can't do it",
    "can’t do it",
    "isn't good",
    "isn’t good",
    "not good",
    "elite",
    "top 5",
    "top five",
]

ANALYSIS_TERMS = [
    "because",
    "since",
    "which lets",
    "spacing",
    "switch",
    "switches",
    "rotation",
    "rotations",
    "defense",
    "offense",
    "efficiency",
    "usage",
    "lineup",
    "lineups",
    "matchup",
    "matchups",
    "pick and roll",
    "screen",
    "coverage",
    "possession",
    "possessions",
    "transition",
    "rim",
    "paint",
    "help",
    "shooting",
    "rebounding",
    "turnover",
    "turnovers",
    "minutes",
    "pace",
]


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20, context=SSL_CONTEXT) as response:
        return json.loads(response.read().decode("utf-8"))


def clean_text(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    text = text.replace("&amp;", "&")
    return text


def usable(text):
    if not text or text in {"[deleted]", "[removed]"}:
        return False
    if len(text) < 35 or len(text) > 650:
        return False
    if "http://" in text or "https://" in text:
        return False
    return True


def classify(text):
    lower = text.lower()
    word_count = len(text.split())
    has_number = bool(re.search(r"\d", text))
    analysis_score = sum(term in lower for term in ANALYSIS_TERMS)
    hot_score = sum(phrase in lower for phrase in HOT_TAKE_PHRASES)
    reaction_score = sum(term in lower.split() for term in REACTION_TERMS)
    punctuation_reaction = lower.count("!") >= 2 or lower.count("?") >= 2
    claim_shape = bool(
        re.search(
            r"\b(is|are|was|were|will|never|always|should|shouldn't|shouldn’t|can't|can’t|could|would)\b",
            lower,
        )
    )
    basketball_subject = bool(
        re.search(
            r"\b(team|teams|player|players|coach|lakers|celtics|wolves|thunder|nuggets|pacers|suns|knicks|mavs|warriors|finals|playoffs|series|defense|offense|bench|starters)\b",
            lower,
        )
    )

    if word_count >= 28 and (analysis_score >= 2 or (analysis_score >= 1 and has_number)):
        note = ""
        if hot_score:
            note = "borderline: evidence/reasoning with hot-take wording"
        return "analysis", note

    if word_count >= 35 and analysis_score >= 1 and not hot_score:
        return "analysis", ""

    if hot_score and word_count >= 8:
        note = ""
        if has_number or analysis_score:
            note = "borderline: bold claim with limited evidence"
        return "hot_take", note

    if basketball_subject and claim_shape and word_count >= 8:
        return "hot_take", ""

    if word_count <= 32 and (reaction_score or punctuation_reaction):
        return "reaction", ""

    if word_count <= 18 and not claim_shape:
        return "reaction", ""

    return "hot_take", ""


def archive_url(before=None):
    params = {
        "subreddit": SUBREDDIT,
        "size": 100,
        "sort": "desc",
        "sort_type": "created_utc",
    }
    if before:
        params["before"] = before
    return f"{PULLPUSH_URL}?{urllib.parse.urlencode(params)}"


def collect_comments():
    rows = []
    seen_text = set()
    counts = {label: 0 for label in TARGET_COUNTS}
    before = None
    pages = 0

    while pages < 80:
        if all(counts[label] >= TARGET_COUNTS[label] for label in TARGET_COUNTS):
            break

        url = archive_url(before)
        try:
            data = fetch_json(url)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"Skipping archive page: {exc}")
            break

        comments = data.get("data", [])
        if not comments:
            break

        for comment in comments:
            text = clean_text(comment.get("body", ""))
            if not usable(text):
                continue
            if text.lower() in seen_text:
                continue

            label, note = classify(text)
            if counts[label] >= TARGET_COUNTS[label]:
                continue

            seen_text.add(text.lower())
            counts[label] += 1
            rows.append({"text": text, "label": label, "notes": note})

        before = min(comment.get("created_utc", before or 0) for comment in comments)
        pages += 1
        time.sleep(1)

    return rows, counts


def main():
    rows, counts = collect_comments()

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["text", "label", "notes"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUTPUT_FILE}")
    print(counts)
    if len(rows) < sum(TARGET_COUNTS.values()):
        raise SystemExit("Collected fewer than 200 rows; run again later or collect manually.")


if __name__ == "__main__":
    main()

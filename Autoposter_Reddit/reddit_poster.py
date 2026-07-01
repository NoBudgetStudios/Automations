import csv
import json
import os
from pathlib import Path

import praw
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent


def load_reddit():
    load_dotenv(ROOT / ".env")

    return praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        username=os.getenv("REDDIT_USERNAME"),
        password=os.getenv("REDDIT_PASSWORD"),
        user_agent=os.getenv("REDDIT_USER_AGENT"),
    )


def load_enabled_subreddits(path="subreddits.csv"):
    csv_path = ROOT / path
    if not csv_path.exists():
        return None

    enabled = set()
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if str(row.get("enabled", "")).lower() == "true":
                enabled.add(row["subreddit"].strip().lower())
    return enabled


def validate_subreddit(post_data, enabled_subreddits):
    sub = post_data.get("subreddit", "").strip()
    if not sub:
        raise ValueError("Post JSON must include subreddit")

    if enabled_subreddits is not None and sub.lower() not in enabled_subreddits:
        raise ValueError(f"Subreddit '{sub}' is not enabled in subreddits.csv")

    return sub


def submit_text_post(reddit, post_data, dry_run):
    subreddit = post_data["subreddit"]
    title = post_data["title"]
    body = post_data["body"]

    if dry_run:
        print(f"[DRY RUN] Text post to r/{subreddit}")
        print(f"TITLE: {title}")
        print(body[:700])
        return None

    return reddit.subreddit(subreddit).submit(title=title, selftext=body)


def submit_media_post(reddit, post_data, dry_run):
    subreddit = post_data["subreddit"]
    title = post_data["title"]

    media_path = post_data.get("image_path") or post_data.get("media_path")
    if not media_path:
        raise ValueError("Media post needs image_path or media_path")

    full_path = ROOT / media_path
    if not full_path.exists():
        raise FileNotFoundError(f"Media file not found: {full_path}")

    if dry_run:
        print(f"[DRY RUN] Media post to r/{subreddit}")
        print(f"TITLE: {title}")
        print(f"MEDIA: {full_path}")
        return None

    # Works for images and supported animated media, depending on subreddit rules.
    return reddit.subreddit(subreddit).submit_image(title=title, image_path=str(full_path))


def maybe_comment_after_post(post, post_data, dry_run):
    comment = post_data.get("comment_after_post", "").strip()
    if not comment:
        return

    if dry_run:
        print("[DRY RUN] First comment:")
        print(comment)
        return

    post.reply(comment)


def post_from_json(json_file):
    load_dotenv(ROOT / ".env")
    dry_run = os.getenv("DRY_RUN", "true").lower() == "true"

    enabled_subreddits = load_enabled_subreddits()
    reddit = None if dry_run else load_reddit()

    path = ROOT / json_file
    with open(path, encoding="utf-8") as f:
        post_data = json.load(f)

    validate_subreddit(post_data, enabled_subreddits)

    if "body" in post_data:
        post = submit_text_post(reddit, post_data, dry_run)
    elif "image_path" in post_data or "media_path" in post_data:
        post = submit_media_post(reddit, post_data, dry_run)
    else:
        raise ValueError("Unknown post type. Use body for text posts or image_path/media_path for media posts.")

    maybe_comment_after_post(post, post_data, dry_run)

    if post:
        print("Posted:", post.url)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Post one Reddit post from a JSON file.")
    parser.add_argument("json_file", help="Example: posts/text_post.json")
    args = parser.parse_args()

    post_from_json(args.json_file)


if __name__ == "__main__":
    main()

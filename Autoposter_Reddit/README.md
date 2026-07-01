# Reddit Auto Poster Pack

This pack lets you prepare Reddit text posts, image posts, and GIF/media posts using Reddit's API.

## Important

Reddit is strict with self-promotion. Do not mass-post the same thing everywhere.

Recommended for a game promo campaign:

- Use `DRY_RUN=true` until every post looks correct.
- Post to 1–2 subreddits per day max.
- Rewrite each post for each subreddit.
- Read each subreddit's rules before posting.
- Do not post the same title/body repeatedly.
- Engage with comments after posting.

## Setup

Create a Reddit app:

1. Go to Reddit preferences / apps.
2. Create an app.
3. Choose `script`.
4. Copy the client ID and client secret.

Then copy `.env.example` to `.env`.

## Install

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Text post

```bash
python reddit_poster.py posts/text_post.json
```

## Image post

Put your image in:

```text
media/images/
```

Edit `posts/image_post.json`, then run:

```bash
python reddit_poster.py posts/image_post.json
```

## GIF/media post

Put your GIF in:

```text
media/gifs/
```

Edit `posts/gif_post.json`, then run:

```bash
python reddit_poster.py posts/gif_post.json
```

## Actually posting

By default:

```env
DRY_RUN=true
```

This only previews.

When ready:

```env
DRY_RUN=false
```

## GIF notes

If a GIF fails, try a smaller file or convert it to `.mp4`. Some subreddit media rules vary.

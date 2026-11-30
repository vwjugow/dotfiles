#!/usr/bin/env python3
"""Upload local images/videos as GitHub attachments and print markdown embeds.

Usage: upload_asset.py <owner/repo> <file> [<file> ...]
Prints one line per file: "<path>\t<markdown embed>" or "<path>\tERROR: <reason>".
Token: $GH_TOKEN, else `gh auth token`.
"""
import json
import os
import subprocess
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UPLOAD_URL = "https://uploads.github.com/user-attachments/assets"
MEDIA_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
    ".webp": "image/webp", ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm",
}
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_VIDEO_BYTES = 100 * 1024 * 1024


def load_token():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True,
                          check=True).stdout.strip()


def fetch_repo_id(repo, token):
    req = Request("https://api.github.com/repos/{}".format(repo))
    req.add_header("Authorization", "token {}".format(token))
    req.add_header("Accept", "application/vnd.github+json")
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())["id"]


def upload_file(path, repo_id, token):
    content_type = MEDIA_TYPES.get(os.path.splitext(path)[1].lower())
    if not content_type:
        raise ValueError("unsupported extension")
    limit = MAX_VIDEO_BYTES if content_type.startswith("video/") else MAX_IMAGE_BYTES
    size = os.path.getsize(path)
    if size > limit:
        raise ValueError("{} bytes exceeds {} limit".format(size, limit))
    with open(path, "rb") as f:
        data = f.read()
    query = urlencode({"name": os.path.basename(path), "content_type": content_type,
                       "repository_id": repo_id})
    req = Request("{}?{}".format(UPLOAD_URL, query), data=data, method="POST")
    req.add_header("Authorization", "token {}".format(token))
    req.add_header("Accept", "application/json")
    req.add_header("Content-Type", content_type)
    with urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())["url"], content_type


def build_embed(path, url, content_type):
    if content_type.startswith("video/"):
        return url
    return "![{}]({})".format(os.path.basename(path), url)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    repo, paths = argv[1], argv[2:]
    token = load_token()
    repo_id = fetch_repo_id(repo, token)
    failed = False
    for path in paths:
        try:
            url, content_type = upload_file(path, repo_id, token)
            print("{}\t{}".format(path, build_embed(path, url, content_type)))
        except Exception as e:
            failed = True
            print("{}\tERROR: {}".format(path, e))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv)

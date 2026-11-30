---
name: github-attach-media
description: >
  Attach local images (png, jpg, gif, webp) and videos (mp4, mov, webm) to a GitHub PR description,
  PR comment, issue, or review reply so they render inline (image or video player), the same as
  drag-and-drop in the GitHub web editor. Use when asked to "attach the video/screenshot to the PR",
  "embed the recording in the comment", "put the screenshots in the PR description", or whenever
  markdown going to GitHub names a local media path that readers could not open.
---

# Attach media to GitHub markdown

A local path in a GitHub comment is useless to readers. Upload the file as a GitHub
user attachment first, then put the returned URL in the markdown.

## How it works

1. `GET https://api.github.com/repos/<owner>/<repo>` -> numeric `id`.
2. `POST https://uploads.github.com/user-attachments/assets?name=<basename>&content_type=<mime>&repository_id=<id>`
   with the raw file bytes as body, headers `Authorization: token <token>`,
   `Accept: application/json`, `Content-Type: <mime>`.
3. Response JSON `url` is `https://github.com/user-attachments/assets/<uuid>`.

Limits (checked before upload): images 10 MB, videos 100 MB. Other extensions are rejected.

## Usage

```bash
python3 ~/.claude/skills/github-attach-media/upload_asset.py <owner/repo> <file> [<file> ...]
```

Output, one line per file, tab separated: `<path>\t<embed>` or `<path>\tERROR: <reason>`.
Exit code 1 if any file failed.

Token: `$GH_TOKEN` / `$GITHUB_TOKEN`, else `gh auth token`. Never print the token.

## Embedding

- Image: `![name](https://github.com/user-attachments/assets/<uuid>)` (script prints this).
- Video: the bare URL on its own line (script prints this). GitHub renders a player for a
  `user-attachments/assets` URL. `[Video](<url>)` also works inside a sentence.
- In an existing body that names local paths: replace each path with its embed. If an upload
  fails, leave the path as plain text and tell the user, do not block the post.

Then post or edit with `gh`, passing the body through a file (never inline, bodies can contain
quotes and backticks):

```bash
gh pr edit <n> -R <owner/repo> --body-file body.md          # PR description
gh pr comment <n> -R <owner/repo> --body-file body.md       # PR comment
gh issue comment <n> -R <owner/repo> --body-file body.md    # issue comment
```

The repository must be the one the comment goes to (`repository_id` scopes access to the
attachment). Private repo attachments are only visible to people with access to that repo.

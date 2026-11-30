---
name: fork-commit
description: >
  Find the commit where the current feature branch forked from its base branch.
  Shows the common ancestor commit even when the base branch has newer commits.
  Use when user asks "common ancestor", "where did this branch start", "where did this branch fork",
  "last shared commit", "last common commit", "fork commit", "first commit not on develop",
  "branch point", "diverge point", "branch split point", or invokes /fork-commit.
---

# Fork Commit Finder

Find the commit where the current branch forked from a base branch.

## Usage

```
/fork-commit [base-branch]
```

- `base-branch` defaults to `develop`, then `main`, then `master` (first that exists).
- If an argument is provided, use it as the base branch name.

## Steps

1. Get current branch: `git rev-parse --abbrev-ref HEAD`
2. If a base branch argument is provided, use it. Otherwise auto-detect:
   ```bash
   git rev-parse --verify develop 2>/dev/null && echo develop || \
   git rev-parse --verify main 2>/dev/null && echo main || \
   echo master
   ```
3. Find merge-base:
   ```bash
   git merge-base <current-branch> <base-branch>
   ```
4. Show the merge-base commit details:
   ```bash
   git log --oneline -1 <merge-base-sha>
   ```
5. Show count of commits on the feature branch since that point:
   ```bash
   git rev-list --count <merge-base-sha>..HEAD
   ```
6. Report to user:
   - The merge-base commit (hash + message)
   - How many commits are on the current branch since divergence
   - The base branch name used

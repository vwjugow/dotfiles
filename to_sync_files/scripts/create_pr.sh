#!/bin/bash
branch=$1
base_branch=$2
if [[ "$OSTYPE" == darwin* ]]; then
    BROWSER_BIN="open"
    COPY_BIN=(pbcopy)
else
    BROWSER_BIN="xdg-open"
    COPY_BIN=(xclip -selection clipboard)
fi

if [[ -z $base_branch ]]; then
    base_branch="master"
fi

repo_url=`git remote -v | grep push | grep origin | awk '{print $2}' | sed 's_:_/_'  | sed 's_git@_https://_' | sed 's_.git\s*$__'`
if [[ $repo_url = *"bitbucket"* ]]; then
    git branch --show-current | "${COPY_BIN[@]}"
    ${BROWSER_BIN} ${repo_url}/pull-requests/new &
else
    ${BROWSER_BIN} ${repo_url}/compare/${base_branch}...${branch} &
fi

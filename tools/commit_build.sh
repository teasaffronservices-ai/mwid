#!/bin/sh
# Validate and commit the already staged build using a complete message file.
set -eu
if [ "$#" -ne 1 ]; then
    echo 'Usage: sh tools/commit_build.sh MESSAGE_FILE' >&2
    exit 2
fi
python3 tools/validate.py --commit-message "$1"
git commit -F "$1"

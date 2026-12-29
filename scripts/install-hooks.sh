#!/bin/sh
set -eu

cd "$(dirname "$0")/.."

if current_hooks=$(git config --get core.hooksPath); then
    if [ "$current_hooks" != ".githooks" ]; then
        printf 'Refusing to replace existing core.hooksPath: %s\n' "$current_hooks" >&2
        exit 1
    fi
else
    status=$?
    if [ "$status" -ne 1 ]; then
        exit "$status"
    fi

    hooks_dir=$(git rev-parse --git-path hooks)
    for hook in "$hooks_dir"/*; do
        case "$hook" in
            *.sample) continue ;;
        esac
        if [ -f "$hook" ] && [ -x "$hook" ]; then
            printf 'Refusing to override existing hook: %s\n' "$hook" >&2
            exit 1
        fi
    done
fi

git config --local core.hooksPath .githooks
printf 'Git hooks installed from .githooks\n'

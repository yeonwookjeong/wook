#!/bin/sh
# Vercel ignoreCommand: exit 0 = skip the build, exit 1 = build.
# Preview builds are skipped to save Build CPU minutes, unless the commit
# message carries [preview] (a 시안 대표님 wants to try before merging).
if [ "$VERCEL_ENV" != "production" ]; then
  case "$VERCEL_GIT_COMMIT_MESSAGE" in
    *"[preview]"*) echo "preview requested"; exit 1 ;;
  esac
  echo "skip: preview build"; exit 0
fi
# Production: skip commits that change nothing under jojeong/.
if git diff --quiet HEAD^ HEAD -- .; then
  echo "skip: nothing under jojeong/ changed"; exit 0
fi
exit 1

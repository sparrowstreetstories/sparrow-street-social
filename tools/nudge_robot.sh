#!/bin/zsh
# Run by the Mac every 15 minutes (launchd: ~/Library/LaunchAgents/com.sparrowstreet.robot-nudge.plist).
# GitHub's own 15-minute timer often fires only once or twice a day, so posts were missed (Dec 2026).
# This asks GitHub to run the posting robot for real, unless a run is already waiting or going.
# The workflow's concurrency group stops two runs overlapping, so nothing can post twice.
export PATH=/opt/homebrew/bin:/usr/bin:/bin
R=sparrowstreetstories/sparrow-street-social
busy=$(gh run list -R $R --workflow post.yml --limit 5 --json status -q '[.[] | select(.status=="queued" or .status=="in_progress" or .status=="waiting" or .status=="pending")] | length' 2>&1)
if [ "$busy" = "0" ]; then
  gh workflow run post.yml -R $R -f dry_run=false 2>&1 && echo "$(date '+%F %T') nudged"
else
  echo "$(date '+%F %T') skipped (busy: $busy)"
fi

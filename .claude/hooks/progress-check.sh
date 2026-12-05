#!/bin/sh
# Stop hook: if code or tests changed but progress.md didn't, make Claude update it before finishing.
input=$(cat)
[ "$(printf '%s' "$input" | jq -r '.stop_hook_active // false')" = "true" ] && exit 0  # no loops
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
[ -z "$(git status --porcelain -- src tests)" ] && exit 0
[ -n "$(git status --porcelain -- docs/learning/progress.md)" ] && exit 0
echo '{"decision": "block", "reason": "src/ or tests/ changed but docs/learning/progress.md did not. Run the progress-update skill, then finish."}'

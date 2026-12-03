#!/bin/sh
# Gives an agent the session starts one line, since no host gives a subagent the session-start text: plumb's
# own agents (which load their skills themselves) the installed version, any other that plumb governs work
# handed to it. Claude Code and Codex read hookSpecificOutput; Copilot CLI takes only JSON with a top-level additionalContext.
input=""
[ -t 0 ] || input=$(cat)
type=$(printf '%s' "$input" | grep -Eo '"agent_(type|name)" *: *"[^"]*"' | head -n 1 | sed 's/.*: *"//; s/"$//')
here=$(dirname "$0")
version=$(grep -Eho '"version" *: *"[^"]*"' "$here/../.claude-plugin/plugin.json" "$here/../.codex-plugin/plugin.json" 2>/dev/null \
  | head -n 1 | sed 's/.*: *"//; s/"$//')
case "$type" in
  # A Codex agent is a hand-made copy that names the version it was built from, so a stale one shows.
  *plumb-*) line="plumb ${version:-of unknown version} is installed: if your instructions name another version, say so as your report's first line." ;;
  *) line="plumb: work handed to you follows the plumb charter: before acting, load the \`plumb\` skill and each plumb skill your brief names or whose description fits the work, unless the brief says the work is outside software engineering. You work for the agent that started you: keep no record, send no review and take no step a yes would need (it does each); end with your runs and findings for it to repeat." ;;
esac
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  printf '{"additionalContext":"%s"}\n' "$line"
else
  printf '{"hookSpecificOutput":{"hookEventName":"SubagentStart","additionalContext":"%s"}}\n' "$line"
fi

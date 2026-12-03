#!/bin/sh
# Gives an agent the session starts, other than plumb's own (which load their skills themselves), one line
# saying plumb governs work handed to it: no host gives a subagent the session-start text. Claude Code and
# Codex read hookSpecificOutput; Copilot CLI takes only JSON with a top-level additionalContext.
input=""
[ -t 0 ] || input=$(cat)
type=$(printf '%s' "$input" | grep -Eo '"agent_(type|name)" *: *"[^"]*"' | head -n 1 | sed 's/.*: *"//; s/"$//')
case "$type" in *plumb-*) exit 0 ;; esac
line="plumb: work handed to you follows the plumb charter: before acting, load the \`plumb\` skill and each plumb skill your brief names or whose description fits the work, unless the brief says the work is outside software engineering."
if [ -n "$COPILOT_PLUGIN_ROOT" ]; then
  printf '{"additionalContext":"%s"}\n' "$line"
else
  printf '{"hookSpecificOutput":{"hookEventName":"SubagentStart","additionalContext":"%s"}}\n' "$line"
fi

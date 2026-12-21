#!/usr/bin/env bash
# Usage: echo "question" | bash swarm-test/ask-letta.sh   (messages the Takeru agent)
here="$(cd "$(dirname "$0")" && pwd)"
# Fall back to the Windows user variable if this process started before it was set.
if [ -z "$LETTA_API_KEY" ]; then
  LETTA_API_KEY="$(powershell.exe -NoProfile -Command "[Environment]::GetEnvironmentVariable('LETTA_API_KEY','User')" | tr -d '\r\n')"
fi
[ -z "$LETTA_API_KEY" ] && { echo "LETTA_API_KEY is not set." >&2; exit 1; }
export LETTA_API_KEY
exec node "$(cygpath -m "$here")/ask-letta.mjs"

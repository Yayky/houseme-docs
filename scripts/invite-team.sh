#!/usr/bin/env bash
# Invite the team to every HouseMe! repository and to the project board.
#
# 1. Ask everyone for their GitHub username (not their real name, not their email).
# 2. Fill them in below.
# 3. bash scripts/invite-team.sh
#
# Safe to re-run. GitHub ignores a duplicate invitation.

set -euo pipefail

# ---------------------------------------------------------------- fill this in
declare -A TEAM=(
  [Kaloyan]="Kaloyan-Ilarionov"
  [Joensley]="joensleycristina2-ops"
  [Vivien]="vivienbk"
  [Adam]="BallaAdamLevente"
  [Andrei]="o_andrei"
)
# ------------------------------------------------------------------------------

OWNER="Yayky"
PROJECT_ID="PVT_kwHOAqE0-c4BqIu_"
REPOS=(houseme-docs houseme-firmware houseme-platform houseme-web houseme-security)

say()  { printf '\n\033[1m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[33m[!] %s\033[0m\n' "$*"; }

# ---------------------------------------------------------------- checks
missing=0
for name in "${!TEAM[@]}"; do
  [[ "${TEAM[$name]}" == "GITHUB-USERNAME-HERE" ]] && { warn "no username for $name"; missing=1; }
done
[[ $missing -eq 1 ]] && { echo "Fill in the usernames at the top of this script first." >&2; exit 1; }

say "Checking the usernames exist"
declare -A VALID=()
bad=0
for name in "${!TEAM[@]}"; do
  u="${TEAM[$name]}"
  if gh api "users/$u" --jq .login >/dev/null 2>&1; then
    echo "  ok    $name -> $u"
    VALID[$name]="$u"
  else
    warn "$name -> $u is not a GitHub user. Skipping them, inviting everyone else."
    bad=1
  fi
done
[[ ${#VALID[@]} -eq 0 ]] && { echo "No valid usernames. Nothing to do." >&2; exit 1; }

# ---------------------------------------------------------------- repos
say "Inviting to repositories with push access"
for repo in "${REPOS[@]}"; do
  for name in "${!VALID[@]}"; do
    u="${VALID[$name]}"
    if gh api --method PUT "repos/$OWNER/$repo/collaborators/$u" -f permission=push >/dev/null 2>&1; then
      echo "  $repo <- $u"
    else
      warn "$repo <- $u failed"
    fi
  done
done

# ---------------------------------------------------------------- project board
say "Adding to the project board with write access"
# The API takes user node IDs, not logins — there is no login field on ProjectV2Collaborator.
COLLAB=""
for name in "${!VALID[@]}"; do
  uid=$(gh api "users/${VALID[$name]}" --jq .node_id)
  COLLAB="$COLLAB{userId:\"$uid\", role: WRITER},"
done
COLLAB="${COLLAB%,}"
if gh api graphql -f query="mutation{ updateProjectV2Collaborators(input:{projectId:\"$PROJECT_ID\", collaborators:[$COLLAB]}){ collaborators(first:20){ nodes { ... on User { login } } } } }" \
     --jq '.data.updateProjectV2Collaborators.collaborators.nodes[].login' 2>/dev/null; then
  echo "  board access granted"
else
  warn "Could not set board collaborators through the API."
  warn "Do it in the UI: project -> ... -> Settings -> Manage access -> Invite collaborators, role Write"
fi

[[ $bad -eq 1 ]] && warn "One or more usernames were skipped. Fix them above and re-run."

say "Done"
cat <<NOTE

Everyone now needs to:
  1. Accept the five repository invitations from their GitHub notifications or email
  2. Open $PROJECT_ID's board: https://github.com/users/Yayky/projects/1
  3. Read docs/GITHUB-GUIDE.md in houseme-docs before touching anything

Next: map the Owner field on the board to real Assignees, so contribution shows in the
GitHub activity trail. That is the whole reason we picked GitHub over Trello.
NOTE

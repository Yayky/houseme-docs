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
  [Kaloyan]="GITHUB-USERNAME-HERE"
  [Joensley]="GITHUB-USERNAME-HERE"
  [Vivien]="GITHUB-USERNAME-HERE"
  [Adam]="GITHUB-USERNAME-HERE"
  [Andrei]="GITHUB-USERNAME-HERE"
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
for name in "${!TEAM[@]}"; do
  u="${TEAM[$name]}"
  if gh api "users/$u" --jq .login >/dev/null 2>&1; then
    echo "  ok    $name -> $u"
  else
    echo "  WRONG $name -> $u  (no such GitHub user)" >&2
    exit 1
  fi
done

# ---------------------------------------------------------------- repos
say "Inviting to repositories with push access"
for repo in "${REPOS[@]}"; do
  for name in "${!TEAM[@]}"; do
    u="${TEAM[$name]}"
    if gh api --method PUT "repos/$OWNER/$repo/collaborators/$u" -f permission=push >/dev/null 2>&1; then
      echo "  $repo <- $u"
    else
      warn "$repo <- $u failed"
    fi
  done
done

# ---------------------------------------------------------------- project board
say "Adding to the project board with write access"
LOGINS=$(printf '"%s",' "${TEAM[@]}" | sed 's/,$//')
gh api graphql -f query="mutation {
  updateProjectV2Collaborators(input: {
    projectId: \"$PROJECT_ID\",
    collaborators: [$(for u in "${TEAM[@]}"; do printf '{userId: null, role: WRITER, login: \\\"%s\\\"},' "$u"; done | sed 's/,$//')]
  }) { clientMutationId }
}" >/dev/null 2>&1 && echo "  board access granted" || {
  warn "Could not set board collaborators through the API."
  warn "Do it in the UI instead: project -> ... -> Settings -> Manage access -> Invite collaborators"
  warn "Give each person the Write role."
}

say "Done"
cat <<NOTE

Everyone now needs to:
  1. Accept the five repository invitations from their GitHub notifications or email
  2. Open $PROJECT_ID's board: https://github.com/users/Yayky/projects/1
  3. Read docs/GITHUB-GUIDE.md in houseme-docs before touching anything

Next: map the Owner field on the board to real Assignees, so contribution shows in the
GitHub activity trail. That is the whole reason we picked GitHub over Trello.
NOTE

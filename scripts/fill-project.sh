#!/usr/bin/env bash
# Fill the HouseMe! GitHub Project with the backlog from docs/ANALYSIS.md
# and the schedule from docs/SPRINT-PLAN.md.
#
# Needs the project scope:   gh auth refresh -s project
# Run once:                  bash scripts/fill-project.sh
# Re-running duplicates items. Delete them in the UI first if you need a redo.

set -euo pipefail

OWNER="Yayky"
NUMBER="1"

say()  { printf '\n\033[1m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[33m[!] %s\033[0m\n' "$*"; }

if ! gh project view "$NUMBER" --owner "$OWNER" >/dev/null 2>&1; then
  echo "Cannot read the project. Run:  gh auth refresh -s project" >&2
  exit 1
fi

PROJECT_ID=$(gh project view "$NUMBER" --owner "$OWNER" --format json --jq '.id')
say "Project $PROJECT_ID"

reload_fields() { FIELDS_JSON=$(gh project field-list "$NUMBER" --owner "$OWNER" --format json --limit 60); }
field_id() { jq -r --arg n "$1" '.fields[] | select(.name==$n) | .id' <<<"$FIELDS_JSON"; }
opt_id()   { jq -r --arg f "$1" --arg o "$2" '.fields[] | select(.id==$f) | .options[]? | select(.name==$o) | .id' <<<"$FIELDS_JSON"; }

reload_fields

# ---------------------------------------------------------------- fields
# Status, Priority, Size and Iteration already exist from the project template.
# Only these three are missing.
ensure_field() {
  local name="$1" dtype="$2" opts="${3:-}"
  if [[ -n "$(field_id "$name")" ]]; then
    echo "field present: $name"
    return
  fi
  say "creating field: $name"
  if [[ "$dtype" == "SINGLE_SELECT" ]]; then
    gh project field-create "$NUMBER" --owner "$OWNER" --name "$name" \
      --data-type SINGLE_SELECT --single-select-options "$opts" >/dev/null
  else
    gh project field-create "$NUMBER" --owner "$OWNER" --name "$name" --data-type "$dtype" >/dev/null
  fi
}

ensure_field "Owner" SINGLE_SELECT "Josip,Kaloyan,Joensley,Vivien,Adam,Andrei,Group"
ensure_field "Discipline" SINGLE_SELECT "Intelligent Technologies,Cyber Security,Network & Cloud,Interactive Media,Group"
ensure_field "Req ID" TEXT
ensure_field "Evidence" TEXT

reload_fields
F_OWNER=$(field_id "Owner")
F_DISC=$(field_id "Discipline")
F_REQ=$(field_id "Req ID")
F_STATUS=$(field_id "Status")
F_PRIO=$(field_id "Priority")
F_SIZE=$(field_id "Size")
F_ITER=$(field_id "Iteration")

# Iteration ids, read live so a reconfigured board still works
declare -A ITER
while IFS=$'\t' read -r title id; do ITER["$title"]="$id"; done < <(
  gh api graphql -f query="{ node(id:\"$PROJECT_ID\"){ ... on ProjectV2 {
    field(name:\"Iteration\"){ ... on ProjectV2IterationField {
      configuration { iterations { id title } } } } } } }" \
    --jq '.data.node.field.configuration.iterations[] | [.title,.id] | @tsv'
)
echo "iterations: ${!ITER[*]}"

# ---------------------------------------------------------------- items
# sprint | req | owner | discipline | priority | size | title
ITEMS=$(cat <<'TSV'
Sprint 1|open-1|Josip|Intelligent Technologies|P0|S|Read the Canvas case text and name the two challenges we cover
Sprint 1|M10|Josip|Intelligent Technologies|P0|S|Publish the message contract where all six can see it
Sprint 1|infra|Josip|Group|P0|S|Create the five repositories
Sprint 1|LO3|Group|Group|P1|S|Fill GROUP_RULES.md rules 5 to 10
Sprint 2|D-1|Group|Group|P0|XS|DECISION: push or pull. The design assumes the node publishes to Mosquitto
Sprint 2|D-2|Joensley|Network & Cloud|P0|XS|DECISION: Fontys VM or GNS3, or both, for the broker and servers
Sprint 2|D-3|Group|Group|P0|XS|DECISION: 20 ft or 40 ft containers, and six rooms or thirteen
Sprint 2|D-4|Group|Group|P0|XS|DECISION: confirm the teachers accept keeping the camera with a reduced privacy position
Sprint 2|T-1|Josip|Intelligent Technologies|P0|M|TEST: an ESP32 associates with the demo network and reaches the broker
Sprint 2|T-2|Josip|Intelligent Technologies|P0|M|TEST: DS18B20 shows at least 2 C below room air on a chilled PLA wall
Sprint 2|T-3|Kaloyan|Intelligent Technologies|P1|S|TEST: RC522 reads a tag through 1.6 mm PLA at 2 to 3 cm
Sprint 2|T-4|Kaloyan|Intelligent Technologies|P0|S|TEST: print coupon for corrugation, cable channel and sensor pocket
Sprint 2|M1|Kaloyan|Intelligent Technologies|P0|L|CAD the 20 ft container shell and one floor tile
Sprint 2|M7|Josip|Intelligent Technologies|P0|M|Firmware skeleton: sample every 2 s, publish every 10 s
Sprint 2|M5|Josip|Intelligent Technologies|P1|M|Firmware: local lighting loop with two-threshold hysteresis
Sprint 2|M10|Josip|Intelligent Technologies|P0|S|Fake publisher emitting the real contract, so nobody is blocked
Sprint 2|M11|Joensley|Network & Cloud|P0|M|Mosquitto broker running and reachable
Sprint 2|M11|Joensley|Network & Cloud|P0|M|Create the database schema from DESIGN.md 6.2
Sprint 2|M11|Joensley|Network & Cloud|P0|M|Ingest skeleton: subscribe, parse, insert one row
Sprint 2|M14|Joensley|Network & Cloud|P1|L|GNS3 base topology, three zones, addressing from DESIGN.md 7.1
Sprint 2|M13|Vivien|Interactive Media|P0|M|Dashboard skeleton rendering one room from the fake publisher
Sprint 2|S9|Adam|Cyber Security|P1|M|Threat model: asset list mapped against OWASP Top 10 and OWASP IoT Top 10
Sprint 2|S8|Andrei|Cyber Security|P1|S|Write the privacy position: no personal data in the prototype, and what a real deployment needs
Sprint 2|M17|Adam|Cyber Security|P1|S|config.h in .gitignore and gitleaks in CI
Sprint 3|M1|Kaloyan|Intelligent Technologies|P0|L|Print the two instrumented room shells and their floor tiles
Sprint 3|M2|Kaloyan|Intelligent Technologies|P0|M|Wire the LED lighting in room 1
Sprint 3|M3|Kaloyan|Intelligent Technologies|P0|M|Mount and wire BME280 and DS18B20 in room 1, Kapton not glue
Sprint 3|M6|Josip|Intelligent Technologies|P1|S|Reed switch on the room 1 door
Sprint 3|M8|Josip|Intelligent Technologies|P0|L|Buffer and replay: 360-slot ring buffer with dropped_count
Sprint 3|M9|Josip|Intelligent Technologies|P0|M|Timestamps at the moment of measurement, ts_valid flag when NTP never synced
Sprint 3|S11|Josip|Intelligent Technologies|P1|S|INA219 on the 5 V rail, first measured power figure
Sprint 3|M11|Joensley|Network & Cloud|P0|M|Ingest validates against the accept bands and stores real messages
Sprint 3|S2|Joensley|Network & Cloud|P1|M|Compute and store dew point, margin and risk level
Sprint 3|M13|Vivien|Interactive Media|P0|M|Dashboard shows live values from the database, not the fake publisher
Sprint 3|M15|Adam|Cyber Security|P0|M|Write the firewall rule table and load the rules in GNS3
Sprint 3|M16|Adam|Cyber Security|P0|M|Demonstrate M16: website reachable, data server refused, denial logged
Sprint 3|S13|Adam|Cyber Security|P2|M|ModSecurity installed in detection-only mode
Sprint 3|GATE|Group|Group|P0|S|GATE Thu 19 Nov: a real reading from a printed room appears on the website
Sprint 3|LO4|Group|Group|P0|S|Retrospective Fri 20 Nov, written up in SPRINT-PLAN.md
Backlog|M4|Josip|Intelligent Technologies|P1|S|Wall surface temperature in room 2
Backlog|M12|Vivien|Interactive Media|P0|M|Web server hosts the website and dashboard
Backlog|M18|Vivien|Interactive Media|P1|M|Write and admin API endpoints reject unauthenticated requests
Backlog|M19|Adam|Cyber Security|P1|XS|Change default credentials on pfSense, broker and database
Backlog|S1|Kaloyan|Intelligent Technologies|P2|M|Make the model modular so units can be combined
Backlog|S3|Kaloyan|Intelligent Technologies|P1|M|Occupancy profile of the common area, by hour of week
Backlog|S4|Joensley|Network & Cloud|P1|S|Detect and log invalid or missing sensor data
Backlog|S5|Vivien|Interactive Media|P1|M|Dashboard history charts as well as live values
Backlog|S6|Adam|Cyber Security|P1|M|Divide the network into internet, DMZ and internal zones
Backlog|S7|Josip|Intelligent Technologies|P2|M|Keycard entry on one room
Backlog|S10|Adam|Cyber Security|P2|M|TLS on the broker, node holds the CA certificate
Backlog|S12|Adam|Cyber Security|P2|S|Management PC can administer both servers
Backlog|C1|Josip|Intelligent Technologies|P2|S|Air quality in the common area
Backlog|C2|Vivien|Interactive Media|P2|S|Energy consumption on the dashboard
Backlog|C3|Vivien|Interactive Media|P2|S|HTTPS on the website
Backlog|C4|Adam|Cyber Security|P2|S|Show firewall logging live during the demo
Backlog|C5|Vivien|Interactive Media|P2|S|Alerts when a value leaves a set range
Backlog|C6|Josip|Intelligent Technologies|P2|M|Radar presence sensing from Challenge 1
Backlog|C8|Josip|Intelligent Technologies|P2|M|Demonstrate solar charging rather than simulating it
Backlog|open-11|Vivien|Interactive Media|P1|XS|Confirm whether the dashboard shows climate and damp, or only the two named graph families
Backlog|open-10|Vivien|Interactive Media|P1|S|Write the formulas and assumptions for living costs and environmental friendliness
Backlog|open-6|Josip|Intelligent Technologies|P1|S|Choose the battery: capacity, chemistry and charge module from the Fontys catalogue
Backlog|open-16|Josip|Group|P1|XS|Confirm the block 3 start and end dates with a teacher
Backlog|open-15|Group|Group|P2|XS|Write the construction worker stakeholder interest and user story
TSV
)

say "Adding items"
count=0
while IFS='|' read -r sprint req owner disc prio size title; do
  [[ -z "${title:-}" ]] && continue

  item_id=$(gh project item-create "$NUMBER" --owner "$OWNER" \
    --title "$req — $title" \
    --body "Requirement: $req
Owner: $owner
Discipline: $disc
Planned: $sprint

Source: docs/ANALYSIS.md (requirements), docs/DESIGN.md (how), docs/SPRINT-PLAN.md (when)." \
    --format json --jq '.id')

  set_select() {
    local fid="$1" oname="$2" oid
    [[ -z "$fid" || -z "$oname" ]] && return 0
    oid=$(opt_id "$fid" "$oname")
    [[ -z "$oid" ]] && { warn "no option '$oname' on field $fid"; return 0; }
    gh project item-edit --id "$item_id" --project-id "$PROJECT_ID" \
      --field-id "$fid" --single-select-option-id "$oid" >/dev/null
  }

  set_select "$F_OWNER"  "$owner"
  set_select "$F_DISC"   "$disc"
  set_select "$F_STATUS" "Todo"
  set_select "$F_PRIO"   "$prio"
  set_select "$F_SIZE"   "$size"

  [[ -n "$F_REQ" ]] && gh project item-edit --id "$item_id" --project-id "$PROJECT_ID" \
    --field-id "$F_REQ" --text "$req" >/dev/null

  if [[ "$sprint" != "Backlog" && -n "${ITER[$sprint]:-}" && -n "$F_ITER" ]]; then
    gh project item-edit --id "$item_id" --project-id "$PROJECT_ID" \
      --field-id "$F_ITER" --iteration-id "${ITER[$sprint]}" >/dev/null
  fi

  count=$((count+1))
  printf '  %2d  %-9s %-9s %s\n' "$count" "$sprint" "$owner" "${title:0:58}"
done <<<"$ITEMS"

say "Done: $count items"

cat <<'NOTE'

One thing the API cannot do: assignees need real GitHub usernames, and the teammates have to
be added as project collaborators. The "Owner" field holds their names in the meantime. Once
they have accounts, map Owner -> Assignees so contribution shows in the GitHub activity trail.
NOTE

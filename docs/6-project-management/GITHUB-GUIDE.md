# HouseMe! — how we use GitHub

**Read this before you touch anything.** Ten minutes now saves an afternoon of untangling later.

If you have never used git beyond cloning something, that is fine — section 4 is written for that.

---

## 1. What exists

**One board, five repositories.**

| Repository                                                       | Who works in it | What goes in it                                                        |
| ---------------------------------------------------------------- | --------------- | ---------------------------------------------------------------------- |
| [`houseme-docs`](https://github.com/Yayky/houseme-docs)         | everyone        | Analysis, advice, design, product flow, sprint plan, the Blender model |
| [`houseme-firmware`](https://github.com/Yayky/houseme-firmware) | Josip, Kaloyan  | ESP32 code for the three nodes, and tests                              |
| [`houseme-platform`](https://github.com/Yayky/houseme-platform) | Joensley        | Broker, ingest service, database, DNS, the EDUCloud servers            |
| [`houseme-web`](https://github.com/Yayky/houseme-web)           | Vivien          | Website, dashboard, REST API                                           |
| [`houseme-security`](https://github.com/Yayky/houseme-security) | Adam, Andrei    | Threat model, firewall rules, WAF, test reports                        |

**Board:** [https://github.com/users/Yayky/projects/1](https://github.com/users/Yayky/projects/1)

### Why five repositories and not one

Six people editing one codebase produces merge conflicts all day. Six people publishing to one agreed
message format produces a system. The repositories are deliberately separate and joined by the
message contract in `DESIGN.md` 6.1 — so **nobody has to wait for anybody else's code to compile.**

You have push access to all five. Use it on your own, and open a pull request on someone else's.

---

## 2. First-time setup

1. **Accept five invitations.** They arrive by email and in your GitHub notifications bell. All five,
   or you will hit "repository not found" and think something is broken.
2. **Open the board** and bookmark it. Click `My items` to see only your own work.
3. **Install git** if you have not. Then tell it who you are, once:

   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your@email.com"
   ```
4. **Clone your repository**, and the docs one:

   ```bash
   git clone https://github.com/Yayky/houseme-docs.git
   git clone https://github.com/Yayky/houseme-firmware.git   # or whichever is yours
   ```

If git asks for a password, it means a token — go to GitHub → Settings → Developer settings →
Personal access tokens, or install [GitHub CLI](https://cli.github.com) and run `gh auth login`, which
handles it for you.

---

## 3. The board

Every item on the board is a piece of work with one named owner. Fields:

| Field                | What it means                                                                      |
| -------------------- | ---------------------------------------------------------------------------------- |
| **Owner**      | Who is responsible. Not "the group", except for the four decisions                 |
| **Discipline** | Which of our four topics it belongs to                                             |
| **Iteration**  | Which sprint it is planned for. Sprints run Monday to Friday                       |
| **Priority**   | P0 blocks somebody else. P1 is this sprint. P2 is nice to have                     |
| **Size**       | Rough effort, XS to XL. Guess, do not agonise                                      |
| **Req ID**     | The requirement from `ANALYSIS.md`, e.g. `M8`. Cross-reference, not decoration |
| **Status**     | Todo → In progress → Done                                                        |
| **Evidence**   | **A link to the thing that proves it is finished**                           |

### The Evidence field is the point

An item is not done because the code runs. It is done when something exists that a teacher can look
at: a pull request, a photo of the wired room, a scan log, a screenshot of the dashboard. Paste that
link into `Evidence` when you move an item to Done.

This is what turns the board from a to-do list into portfolio material. Our grade is LO3, project
organisation — and a board filled in the night before the review looks very different from one
maintained for six weeks, because GitHub timestamps everything.

### Do not start work that is not on the board

If you want to do something that is not there, add it. Takes fifteen seconds and means the rest of us
can see it. Press `Ctrl + Space` on the board, or click `+ Add item`.

---

## 4. Daily workflow

Say you picked up `M8 — Buffer and replay`.

**1. Claim it.** On the board, set Status to `In progress`. Do this *before* you start, not after, so
nobody duplicates your work.

**2. Make a branch.** Never commit straight to `main`.

```bash
git checkout main
git pull                          # get everyone else's work first
git checkout -b M8-buffer-replay  # requirement ID, then a short description
```

**3. Work. Commit often, in small pieces.**

```bash
git add .
git commit -m "M8: ring buffer stores 360 readings"
```

Start the message with the requirement ID. Six weeks from now, `git log` is evidence of who did what,
and "fixed stuff" proves nothing.

**4. Push and open a pull request.**

```bash
git push -u origin M8-buffer-replay
```

GitHub prints a link. Open it, write two sentences about what you did, and create the pull request.
On your own repository you can merge it yourself — but **open the PR anyway**, because it is the link
you paste into `Evidence`.

**5. Finish it.** Merge, then on the board set Status to `Done` and paste the PR link into `Evidence`.

```bash
git checkout main
git pull
```

### If you break something

Nothing is unrecoverable except a pushed secret. `git log` and `git revert` undo commits. Ask before
you force-push anything.

---

## 5. Rules

**Never commit a password, Wi-Fi key or API token.** This is requirement M17. Credentials go in a file
that is gitignored — `houseme_node/secrets.h` for firmware, `.env` elsewhere, both already set up. A
credential pushed to GitHub cannot be deleted, only rotated, and the history keeps it forever.

**Do not push to `main` on somebody else's repository.** Branch and open a pull request. On your own,
branch anyway.

**Pull before you start.** `git pull` on main, every time. Most merge conflicts come from skipping it.

**If the design and your code disagree, fix the design too.** `DESIGN.md` is assessed evidence. A
design document nobody updated stops being a design document and becomes fiction.

**Say when you are blocked on Wednesday**, not on Friday. Blocked items on the board should say so in
a comment.

---

## 6. The weekly rhythm

Straight from `GROUP_RULES.md`, now attached to the board:

| Day                 | What happens       | On the board                                                                                             |
| ------------------- | ------------------ | -------------------------------------------------------------------------------------------------------- |
| **Monday**    | Plan the sprint    | Move next sprint's items into the current iteration. Confirm every item has an owner                     |
| **Wednesday** | FeedPulse check-in | Show a teacher what exists and get it logged. Raise blockers out loud                                    |
| **Friday**    | Progress review    | Everything claimed as done has an Evidence link. Anything unfinished moves or gets dropped with a reason |

**Wednesday matters most.** Evidence a teacher has not validated is not graded at all. Show work in
progress — an unfinished thing well argued beats a polished thing nobody saw.

---

## 7. Where things are written down

| Question                                                    | Document                         |
| ----------------------------------------------------------- | -------------------------------- |
| What problem are we solving, and what are the requirements? | `ANALYSIS.md`                  |
| Why did we choose this instead of that?                     | `ADVICE.md`                    |
| How does it actually work?                                  | `DESIGN.md`                    |
| What is the sequence of events?                             | `PRODUCT-FLOW.md`              |
| Who does what, by when?                                     | `SPRINT-PLAN.md` and the board |
| What parts do we need?                                      | `HARDWARE-BOM.md`              |
| What have we agreed as a group?                             | `GROUP_RULES.md`               |

All in `houseme-docs`. Edit them — they are the group's, not one person's. Open a pull request if you
are changing somebody else's section.

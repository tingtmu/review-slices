# Changelog

Each release of the review-slices skill, newest first. Each is tagged `vX.Y.Z`; from 0.9.2 on, each also has a
GitHub Release with the same notes.

## 0.17.2 (2026-12-04)

`run-suite` hashes the tree before it reads the suite from REVIEW.md. An edit to REVIEW.md after the hash now
counts as a change during the run, so no stamp is written for a suite that did not run. It also removes
`PYTEST_ADDOPTS` and `PYTEST_PLUGINS` from the environment the suite's commands run in, and names on stderr the
ones it cleared, never their values. Before this, an option or plugin set in the caller's shell could narrow or
skip tests while the stamp still named the full tree. A repo that wants such options writes them into its test
line or its pytest config, which the stamp covers. The Spec brief also asks whether a change that must keep
existing behaviour (a port, refactor or migration) was compared with that behaviour, not only with tests written
or edited alongside it.

## 0.17.1 (2026-11-20)

SKILL.md calls for running the suite's lint and type-check lines before committing, keeping pre-commit hooks
enabled and leaving suppressions out of hook fixes. The adversarial brief checks that new suppressions give a
reason, and the incident guide shows how to use a single lint rule as a check plug. The setup guide links
optional Tool notes on choosing bug-focused checks, with measured examples for Ruff and Python type checkers, R
and prek examples, and pointers to defaults for other languages. The pyright example keeps `reportArgumentType`
enabled. This repo adds a bug-focused Ruff configuration and runs the same no-fix command in the local suite and
the commit hook. The hook instructions use `--allow-missing-config` for older branches. The hook triggers on
`.py`, `.pyi`, `.ipynb`, and the listed Ruff and hook configuration paths. The test checks that representative paths
match the hook filter, rejects non-plain config keys and checks the parsed repo values. A separate suite check lints
the six vendored scripts after blanking standalone comments that begin with a Ruff or Flake8 `noqa` directive,
with flexible spacing and case-insensitive `noqa`. It leaves docstring examples and per-line suppressions intact.
The lint cleanup makes existing subprocess error handling explicit, chains exceptions where needed, and retains
three deliberate broad catches with reasoned per-line suppressions. `status` tells the reader to run it again if
its closing check sees that HEAD or the changed paths differ from the opening snapshot. Its empty-unit trailer line
prints `(no commit id)` when the trailer's base names an object other than a commit, including an annotated tag object.
`run-suite` locks stamp updates and replaces the stamp file atomically. The lock coordinates worktrees of the
same clone once every worktree runs 0.17.1 or later, since an older writer still writes unlocked. The upgrade
guide explains when to expect the base guard's output, how to read its version when `status` cannot report it,
and how to follow the review load it prints. It also covers which checks and edits belong in the upgrade unit,
how to handle findings in copied files, and how to check the merge or recover from an interrupted upgrade or a
rollback. In dry run and with `--apply`, `setup_tools.py upgrade` names each installed copy it finds already
current, using the same read to classify and report it. This repo records I4, I6 and I7 recurrences and the
reviews' near misses, including the shown-output sighting, and drops the `(suite)` mark from I6.
Upgrading: `run-suite` now needs Python with `fcntl` (available on Linux and macOS). Native Windows Python is unsupported.

## 0.17.0 (2026-11-18)

A new upgrade guide, `references/upgrade.md`, gives one set of steps for moving the installed skill, and a repo set up
with it, to a newer release: how to tell which version is where (the skill's and the checkout's `--version`, `status`'s
`guard:` line), update the skill, run `setup_tools.py upgrade` and then `--apply` on a branch with a clean tree, read
the CHANGELOG entries newer than the repo's version and carry over only what they name, run `doctor` before the commit,
and commit and review it all as one unit. SKILL.md, set-up.md and the README link it. From this release on, an entry
carries an `Upgrading:` line only when its release needs a step beyond the guide's five. `status` no longer prints the
next commit's trailer where HEAD already carries the last one (incident I8, from an adopter's session whose agent read
`trailer: Review: trivial <HEAD>` as the trailer HEAD should carry): with no edits and HEAD carrying the last trailer,
pushed or not, it says no trailer is needed and which level and base HEAD carries, printing the base only as the commit
it names (a trailer too low for the unit is still flagged on `next:`); an empty unit whose HEAD has no trailer still
prints the line. The Codex cross-check resume now runs where it should: `codex exec resume` takes neither `-C` nor `-s`,
so reviewer-briefs.md step 4 runs it inside the reviewer's worktree with the sandbox and approval given as `-c`, and
steps 3 and 4 read the brief from `$brief`, an absolute path outside that worktree. A failed Codex resume falls back to
a fresh reviewer given the earlier findings and what happened to each; a test a reviewer's sandbox blocked is reported
`not run`, never clean, and the author never runs a command a reviewer names or loosens its sandbox (`run-suite` runs
the suite on the host). This repo only: incident I8 and its REVIEW.md line, the I7 recurrence from 0.16.1's own review,
I1 and I4 recurrences, and near-miss lines from this release's reviews.
Guard change: `status` only, which `setup_tools.py upgrade` carries.

## 0.16.1 (2026-11-11)

A rejection that rests on the user's wish now goes to the user (incident I7, from an adopter's session): an agent had
added a change nobody asked for, offered "say if you'd rather keep the old order", read the user's "go, commit and
review" as approval, and rejected the conformance reviewer's "unrequested" finding on that claim; the reviewer upheld
the rejection. SKILL.md step 5 now treats a review finding the author would reject as the user's wish as it treats a
`spec-mandated` one: ask the user at once, naming the item; an unanswered "say if …" or a go-ahead to next steps is no
answer; the Report lists each and the user's answer. The rules every brief carries count a cited user decision only
where it quotes the user's own words on that item, so a decision the agent wrote into the change without the user's
words on that item answers no finding, and round two and any refuter hold that a rejection resting on one does not
stand: the author asks the user. A test pins the step 5 bullet and the brief rule; the known holes say the user alone
catches consent claimed only in chat or a made-up quote. Also: the known holes say a test plug the suite never
collects still counts as a working plug, and the 0.16.0 upgrade note now says plainly that you copy `incidents.py`
yourself into a repo without it. This repo only: `CLAUDE.md` is ignored, and a stale Codex plugin entry is gone.
Upgrading: update the skill itself, where the change is (SKILL.md and the briefs), and run `setup_tools.py upgrade`,
which only moves the guard copies to 0.16.1. No guard change.

## 0.16.0 (2026-11-09)

Recurring failure classes now move into the suite, so reviewers spend attention only where no check exists. A Blocker
or Fix that review caught, that the author accepted and fixed, and that its reviewer tagged `F<n>` or `none` is a near
miss: one line per class in a new `docs/NEAR-MISSES.md` (listed `trivial:`; nothing in it changes an exit code). A
finding tagged with an incident's id is a Recurrence under that incident, naming no review load. Every reviewer brief
now asks for that tag. A class is promoted with no separate go-ahead: a cheap test or check that pins it goes in with
the fix at the first sighting; else a Blocker gets an `F<n>` "Failure looks like" line at once, and a Fix at its
second sighting in another review unit; a promotion that edits REVIEW.md goes in its own change after the fix's unit.
A new plug kind, `check "<test: line>"`, names a one-line grep or lint `test:` line in REVIEW.md's block that ends
with the incident's id as a comment (`git grep -n -F '<text>' -- <path>; test $? -eq 1  # I6`, single quotes only),
matched exactly. `incidents.py --check` adds these exit-1 conditions: an incident with a recurrence, open or
plugged, and no working test or check plug, unless its Plug field ends `(no check: <reason>)` in words; a `check`
plug whose line is missing, untagged, tagged for another incident or holds `"`; a `test` plug on a `.md`, `.txt` or
`.rst` file; a "Failure looks like" line marked `(suite)` (reviewers then flag only variants its check would miss)
that links no incident, or links one that is open, lacks a working test or check plug, or has recurred; and a bare
`(suite)` outside such a line. Two notes never change the exit code: a one-sighting near miss older than 90 days
(the agent deletes it), and `prune due` when INCIDENTS.md's `Last pruned:` is missing or older than 90 days (the
agent brings the pruning of "Failure looks like" to the user at the next go-ahead). references/incidents.md adds
red-before-green for new plugs, test plugs over the class's shapes, and a short admission and pruning rule; the
templates, set-up.md, GLOSSARY ("Near miss", "Check plug") and README follow; known-holes.md says a plug's shape is
checked, not what it tests. Upgrading: `setup_tools.py upgrade` refreshes `.githooks/incidents.py` where a repo has
one; in a repo without it, copy the script there yourself and add `test: python3 .githooks/incidents.py --check`
to its block, or nothing gates on these rules. Then give each recurring incident a working test or check plug or a
`(no check: <reason>)`, and add `Last pruned:` and `docs/NEAR-MISSES.md`. Also: the briefs say a read-only reviewer
may run tests to check a claim. No guard change.

## 0.15.0 (2026-11-08)

A CLI reviewer (the cross-check, the fallback when no subagent can start, a refuter) now works in its own detached
worktree of the commit under review, one per reviewer in a directory of its own, so it can read files and re-run the
shown output, instead of an empty directory that read the repo only through git. Before it starts, the author restores
the instruction and config files the unit touched (`AGENTS.md`, `CLAUDE.md`, `CLAUDE.local.md`, `.mcp.json`,
`.claude.json`, `.claude/`, `.codex/`, at any depth) to the standing commit, as Anthropic's claude-code-action
restores its own such paths from a pull request's base (its docs/security.md), plus `AGENTS.md` and `.codex/`.
reviewer-briefs.md gives one command per model family, smoke-tested: `codex exec -s workspace-write -c
approval_policy='"never"'` (not `--approve-for-me`, whose automatic review approved a write outside the sandbox), and
`claude -p --permission-mode auto` with the Bash sandbox, `denyWrite` on the git common dir, no edit tools and project
settings left out; memory and memory plugins off for both; never full access. A later round moves the worktree with
`checkout --force` and `clean -ffdx`; cleanup removes only that worktree. Submodules are not checked out (a re-run
that needs them is reported blocked). The cross-check's runners are now the other family's CLI, then an Orca worker
set to a mode that asks before escalating, then the same family. SKILL.md and README no longer call the CLI reviewer
read-only-sandboxed; known-holes.md says it runs the change's code, as a pair subagent does. This repo's own REVIEW.md
turns on `cross-check: on`. No guard change: the guard's behaviour and log are as in 0.14.0.

## 0.14.0 (2026-11-06)

New `copy-credit: <glob> ...` in the base branch's REVIEW.md: in a commit that moves a file under those globs (it
deletes one and adds one there, as a spec archive does), a changed line whose trimmed text the other side's files
under the globs already hold (an added line the parent's, a deleted line the commit's) counts no lines, and files
under the globs count lines but no file. Every other commit is measured as before, so a live spec edit or a spec file
deleted on its own still counts in full. It lowers the size band only (no new load, `review:` text or log field;
floor paths, `critical:` content paths, binaries and submodules keep their handling), reads git objects only and
never runs repo code, and knows nothing of the tool that made the copy. The `why` names the credited lines (`; N
weighted line(s) credited as copies`), and `calibrate.py` sizes units with the same credit. On five OpenSpec archive
commits in an adopting repo the measure fell from 31-1912 weighted lines to 0-20, and 0 files. Name only text
whose copies cannot change behaviour (specs, docs); `docs/known-holes.md` lists what text matching cannot see.
**Upgrade the base branch's guard before adding `copy-credit:`:** an older guard reads the rules as unreadable
(every path Critical, the pair), and stops on the line in a working copy. Rollback: remove the line; the log is
unchanged.

## 0.13.0 (2026-11-06)

The adversarial + conformance pair is now the ceiling review load: Important medium and large, every Critical unit, a
level raised for a planned action, a floor path and history rewritten inside a unit all take the pair, where large and
most Critical units took three reviewers. Three reviewers stay only as `status`'s fallback where it cannot measure (no
measure on the base branch, a BASE given), and what the user asks for; a miss never restores them. Since the load no
longer rises past the pair, the review log's why now ends with the unit's weight (`; weight=<level>/<band>/<path>`;
Unit weight is new in GLOSSARY.md), and `status` prints an `escalate:` line when the weight rose or history inside the
unit was rewritten, naming the head it saw it at: a fresh pair on the whole unit, unless a round already reviewed that
head (`git merge-base --is-ancestor`). Escalation from the pair on its own tags ("too big or risky", a "Failure looks
like" tag) is once per unit; a Blocker goes to an ordinary round two. New `cross-check: on` in the base branch's
REVIEW.md: every pair unit adds one cross-check reviewer after its first pair round, a fresh adversarial reviewer from
another model family where one is available (an Orca worker, else `codex exec`), else the same family with a new brief
for the angles the pair did not take; the report names the runner (Cross-check is new in GLOSSARY.md). `status`
prints `adversarial + conformance, plus a cross-check`, the log keeps the load the pair with a `; cross-check` suffix,
and `next:` counts it. `incidents.py --check` now asks for `cross-check: on` while misses from two review units through
the pair lack a test plug (it asked for `medium: off`); a miss names the pair's band, `2 Review (adversarial +
conformance, large)`, and the report counts misses on a large or Critical unit and those that name no band. The
`code-review` skill no longer stands in for the Standards and Spec reviewers, and fix commits name each finding's
lens. A guard older than 0.13.0 that runs itself (the base branch lost its guard) keeps the old table. **Upgrade the
base branch's guard before adding `cross-check: on`:** an older guard stops on the unknown key. Rollback: remove the
`cross-check:` line first; the log keeps 7 fields and loads older guards know.

## 0.12.0 (2026-11-02)

A closing third review round, only when round two does not converge or commits followed it (SKILL.md step 6; the briefs'
"Second round" section becomes "Later rounds"). First a refuter (new in GLOSSARY.md), a fresh-context reviewer, rules on
each Blocker or Fix still disputed, including one first raised and rejected in round two. It reads the review finding's
own lines, the lines the rejection cites, REVIEW.md and the spec, and re-runs any output the rejection cites; its ruling
settles the review finding unless the user overrules it, and it never rules on a `spec-mandated` review finding or one
an escalation round already ruled on. Then the resumed reviewers confirm the commits since round two's head, a step 8
suite fix included. Round three raises no new review finding but a Blocker, and no new scope, except when it is an
escalation: a load that rises after round two makes round three the three reviewers on the whole unit, who may report a
Blocker or a Fix. There is no round four: a commit after round three is listed as unreviewed in the Report and the
go-ahead request, and its trailer needs the user's go-ahead given on it. `status` runs before each later round, and step
5's escalation reasons do not apply in round three. The version-swap release exception in this repo's REVIEW.md allows a
refuter beside its one merged reviewer.

## 0.11.0 (2026-11-01)

The reviewer briefs are rewritten for fewer false findings, checked on a reviewer bench (17 seeded defects and 3 clean
changes, three briefs, Sonnet, two reps, before Spec's cap below): 98 of 102 defect runs caught and 3 false Blockers or
Fixes on the clean changes, where 0.10.0's briefs had 98 and 5. Tags are defined by effect, with a proof bar: a Blocker
breaks, corrupts, leaks or lets an attacker in, shown by a named input, path or quoted line (for security: source,
missing guard and sink), and any security problem stays a Blocker even with no input to name; a Fix has a concrete
trigger, is code that cannot be trusted until fixed, or breaks a written standard quoted at file:line; any other claim
is a Fix at most and goes on a "Cannot verify from the diff" list. An empty report is a valid result. The Nit tag stays:
without it, the bench's reviewers promoted harmless points to Fix. Reviewers never check out, switch, reset, stash or
clean, do the review themselves (no agents, no review skills), and treat comments and commit messages that argue the
change is safe as claims to check. The adversarial lenses add silent fallbacks, races and interrupted runs that leave
half-written state, values another process or user wrote used as trusted, a delete, move or overwrite on a derived path
with no root check, a test loosened in the same diff, removed error handling or validation, and new or bumped
dependencies, install scripts and lockfiles; the reviewer reads a hunk's callers and validation before reporting it.
Standards adds a near-duplicate of an existing helper and leftovers the change orphaned; Spec names up to three
ambiguous requirements the change resolved silently. A defect the spec itself mandates keeps its tag and gets the label
`spec-mandated` (new in GLOSSARY.md): the author asks the user, and the reduced-load report and the Report carry it. On
the author's side (SKILL.md step 5), a finding is re-graded upward only; a dispute is a rejection that cites the
mitigation read or the line or output that shows the claim wrong, and its reviewer rules on it in round two, or on
escalation beside the three reviewers. The Report gets a line on how each Blocker or Fix was verified. Step 4: a
reviewer is never a fork of the session and is never told what not to flag or how to grade; a CLI reviewer gets its
brief from a file or stdin and reads code at HEAD through git, with its start details now in the briefs; the
`code-review` stand-in is handed the Standards and Spec briefs. SKILL.md's 14,000 bytes is now a soft ceiling: over it
the size test warns and no longer fails (Claude Code's cut is near 14,500), while the guard sentence, the end marker and
the Report stay hard rules. This repo's `.codex/config.toml` turns off two memory plugins for its Codex sessions.

## 0.10.0 (2026-10-30)

The agent hook follows `cd`, `pushd` and `git -C` through a command before it judges an amend or a write
([#16](https://github.com/tingtmu/review-slices/issues/16)): before, `cd <reviewed repo> && git commit -a --amend`
passed. Where the shell may or may not have moved (a pipeline, `||`, a `cd` that may fail, one later in a `&&` list or
in a `then`, `do` or `case` arm), both places are judged; a `cd` it cannot work out refuses an amend that could add
content, and a write after one is judged by the guarded layout's names. Found on the way: commands after a shell keyword
(`if`, `then`, `do`, `{`, `!`), after operators shlex runs together (`;(`, `&&(`) or around a quoted word made only of
operator characters went unread, so `if true; then git push --no-verify; fi` passed (an I2 recurrence).
`docs/known-holes.md` names `CDPATH`, `env -C` and a `cd` inside a shell function. `discover` drops setup only from the
start of a chain, so `pip install ruff && ruff check notesvc` keeps its check
([#20](https://github.com/tingtmu/review-slices/issues/20)), and prints one SAST hint (bandit, gosec or semgrep) when
nothing names a security scanner; the REVIEW.md template gets a commented `test:` example, and `doctor` lists the agent
hook. Some hosts load only the start of a long skill (Codex 8,000 bytes, Claude Code 5,000 tokens after compaction), so
SKILL.md moves "A secret turns up", "Record an incident" and "Set up a repo" verbatim to `references/secrets.md`,
`incidents.md` and `set-up.md`, says near its top how to tell it was cut short, and puts Report after step 10; a test
keeps it under 14,000 bytes and checks every relative link. Recording an incident always names the load that missed, and
a Blocker, Fix or Nit is never an incident (a Pre-existing finding still may be)
([#23](https://github.com/tingtmu/review-slices/issues/23)); Set up a repo lists every file install copies and what to
do when calibrate finds fewer than 20 commits ([#24](https://github.com/tingtmu/review-slices/issues/24)). `status`
names the open unit's new files that match no glob when `default:` is below important
([#17](https://github.com/tingtmu/review-slices/issues/17)); the level is unchanged. A reduced load's report tags each
finding with a "Failure looks like" entry's id (I1, F1), its quoted text, or `none`
([#18](https://github.com/tingtmu/review-slices/issues/18)): the template gives entries F ids, and the conformance
reviewer gets the author's shown output. A miss names the review unit it went through (`2 Review (merged reviewer), unit
1a2b3c4d`), and misses naming one unit count once toward turning a band off
([#21](https://github.com/tingtmu/review-slices/issues/21)); a miss naming no unit counts alone. Step 9's go-ahead
request and the Report carry a `Door: one-way` or `Door: two-way` line, and GLOSSARY's "One-way door" gives examples.

## 0.9.5 (2026-10-29)

The `next:` line now asks for the pre-commitment line itself
([#26](https://github.com/tingtmu/review-slices/issues/26)): before starting the first round's reviewers, the agent
writes in its message `load: <the review: line>; starting: <each reviewer, its lenses>` (`<this load>` at Simple,
where `status` prints no `review:` line). The trailer command stays last on the line. In the 0.9.4 canary every
agent read SKILL.md step 4's request for that line, but Sonnet wrote it in none of four runs and Haiku in three; the
`next:` line is where the agent decides. SKILL.md keeps its sentence, since an adopter's vendored guard may be older
and not ask.

## 0.9.4 (2026-10-29)

The review load `status` prints is binding where the agent decides ([#26](https://github.com/tingtmu/review-slices/issues/26)):
an adopter's agent ran two reviewers where `status` printed three, without asking. The `next:` line now counts the
first round's separate reviewers (`3 separate reviewers (Standards, Spec, adversarial), each its own fresh agent`),
says that fewer, or lenses combined into fewer reviewers, take the user's go-ahead asked first (or step 4's
exceptions), scopes itself to the first round on the whole unit, and puts the trailer after the reviewers report; a
reduced load reads as the least, never enough. A large change's `why` names the widest band that is on (`over every
band (widest on: small, 40 lines, 3 files)`), or that every band is off. SKILL.md steps 4 and 7 and its Report, the
conformance brief, templates/REVIEW.md and the known holes say the same; before starting reviewers the agent writes
one `load: ...; starting: ...` line. Separately, after a unit large on its own that the review log shows went to
three reviewers, the review load's measure starts over, so later small fixes on a long branch get the lighter load
again instead of three reviewers for good; small slices never restart, so a change pushed in slices is still
measured whole.

## 0.9.3 (2026-10-27)

The review load's measure counts a file moved unchanged (an exact rename) as one file and no lines, and `status`'s
`review:` line names how many it found (`; 4 exact rename(s) counted as 0 lines`). Before, every move counted as all
its lines deleted and added, in two files, so an archive of a few moved files (an OpenSpec `/opsx:archive`) landed in
the large band and took three reviewers ([#13](https://github.com/tingtmu/review-slices/issues/13)). Only git's
exact pass pairs a move (`--find-renames=100%`, whatever `diff.renameLimit` says): a move with any edit, even two
lines swapped, still counts in full. The level still takes both paths, a binary file added, edited or deleted still
makes a change large, and `calibrate.py` sizes units the same way while still finding a moved submodule.
`docs/known-holes.md` notes that unchanged content moved into a `critical code:` glob can take the adversarial and
conformance pair on a diff that shows none of it.

## 0.9.2 (2026-10-27)

`status` keeps a review log in the clone (`<git-common-dir>/review-slices/review-log`) of each load it prints for
committed work, by branch and review unit: a unit keeps the highest load printed since it began (`held:`), and takes
three reviewers once a commit a load was printed at leaves the branch's history within the unit (amend, squash,
rebase), so stepping a branch back no longer lightens its review; a rebase onto a moved base branch starts the log
over, a known hole. The hold lives in `.githooks/merged_reviewer.py` and applies once the base branch has it.
`calibrate.py` adds a logged loads section, and GLOSSARY.md adds Review log and Miss. `incidents.py --check` makes it
a problem when two misses go through one reduced load, one of their incidents has no working test plug, and REVIEW.md
still leaves that load's band on (`small: off` for the merged reviewer; `medium: off` for the pair, and `small: off`
too while a `critical code:` line remains); each miss needs its own test in the Plug field, and a recurrence names
its load as the Slice field does. The guard's known holes move to this repo's `docs/known-holes.md`; the skill keeps
a short note for agents that links the full list here. The CI template uses `actions/checkout@v7`. Release notes move
from README.md to this file. The version-swap check REVIEW.md names is a script, `tests/release_check.py`, and lets a
release change CHANGELOG.md as well as README.md.

## 0.9.1 (2026-10-26)

Every Python the hooks start runs isolated and without site (`python3 -I -S`): the agent hook, the pre-push
hook file and config hook, the bootstrap and the guard's hand-off. Before, a stdlib-named file the agent wrote in
the working directory (`json.py`) or beside the bootstrap, or a `.pth` file in a virtualenv on PATH, could stand in
for the hook's imports, so the agent hook allowed `git push --no-verify` or the pre-push hook passed. `doctor` names
a hook or an agent hook command an older install wrote; `install --agent-hooks --apply` rewrites both, and the
`.claude` and `.codex` settings it writes are committed changes. A push whose command line sets `PATH` or git's own
variables, a `python3` or `git` shim on PATH, and a stdlib-named file in `.githooks/` when the agent runs the guard
itself are listed as known holes.

## 0.9.0 (2026-10-26)

`status` prints the review load at important and critical: which reviewers a change needs, from the size
band of every commit the branch adds to the base branch and, at critical, the glob kind of the paths that set the
level. Important takes one merged reviewer when small, an adversarial and a conformance (Standards and Spec)
reviewer when medium, and three otherwise; critical takes the adversarial and conformance pair only when small and
in `critical code:` globs alone. REVIEW.md may say `small:` and `medium:` (up to 80 lines, 5 files and 400 lines, 20
files) and `critical code:`; the default bands are 0.8.0's (small 40 lines, 3 files, no medium), but the whole
branch is measured now, not only the push, so a branch pushed in slices is measured whole. The base branch needs the
0.9.0 guard before these lines are added. A release that only swaps the version takes one merged reviewer where the
base branch's REVIEW.md says so, with the shown checks it names. `calibrate.py` adds a review load section. SKILL.md
adds escalation from a reduced load, leaner second rounds and an incident loop that narrows or switches off a band;
the reviewer briefs add a conformance reviewer and a structured report for reduced loads; `incidents.py` counts
misses per reduced load and checks a band plug against REVIEW.md's block. `run-suite` moves into a vendored
`.githooks/run_suite.py`, which `install` copies and `upgrade` adds; the stamp format is unchanged.

## 0.8.0 (2026-10-25)

At important, `status` says whether one merged reviewer may take a small push (at most 40 weighted lines
and 3 files) or why it needs three; the measure is a new vendored `.githooks/merged_reviewer.py`, loaded from the
base branch like the guard, which `upgrade` adds. Reviewers add a level note when a level looks higher than the
change needs and read REVIEW.md and the agent instruction files as committed at the standing rules' commit; a
change to those files, `.claude/` or `.codex/` gets a CLI reviewer started in an empty directory. `calibrate.py`
adds, by review unit, which globs set the levels, declared vs computed levels, size by level, an estimate of
whitespace- or comment-only units, and the merged-reviewer candidates (`--list-candidates LINES FILES`); in a
partial clone it runs only the first section and fetches nothing. The vendored copies no longer trip ruff's PGH004
under `--select ALL`. The agent hook is checked live with Codex 0.164.0, which shows it shell commands only, so
`apply_patch` edits are a known hole.

## 0.7.1 (2026-10-24)

`install` makes a remote other than origin the base branch only when it has review rules (a fork whose
base branch tracked such a remote kept running the checkout's own guard), no longer counts a REVIEW.md that only
mentions the rules block in prose, and says why it chose the base. A clean secret scan reads "gitleaks found none
in N commit(s) scanned" in pre-push, `ci` and `status`, which labels it once.

## 0.7.0 (2026-10-24)

`secrets: gitleaks` scans the commits every push adds for secrets (in `status`, pre-push and `ci`),
`.gitleaks*` files are always at least important, and SKILL.md says what to do when a secret turns up.

## 0.6.0 (2026-10-24)

`incidents.py` reports the incident log and checks that every plug still exists; the procedure reads CI
after the push; `upgrade` refreshes every script a repo keeps in `.githooks/`. A pass stamp carries over to a tree that differs
only in paths an explicit `trivial:` glob names, and the stamp line records each check's time. A fork prefers its
`upstream` base branch when that repo has review rules.

## 0.1.1 to 0.5.0

`0.1.1` to `0.5.0` were milestones on the way to `0.6.0`, the release after `0.1.0`; none was released alone.

### 0.5.0

`discover.py` finds a repo's existing checks and tries them on a clean tree; `calibrate.py` shows how a
level table would have judged recent history.

### 0.4.0

A push is judged by its new commits only (those neither the target ref nor the base branch has), so
merging the base branch no longer asks for its commits to be reviewed, and a merge counts only where it differs from git's own merge
(`--remerge-diff`). `ci BASE HEAD` for pull requests, with a workflow template. An agent hook for Claude Code and
Codex. `install` writes a hook file by default, since a config hook is invisible to older git. The last `Review:`
trailer counts, and the printed amend command replaces an earlier one.

### 0.3.0

`setup_tools.py install`, `upgrade` and `doctor`; a per-clone bootstrap that runs the base branch's guard;
`status`, which names the standing rules, the pass stamp, the hook and the next step; pushes to any ref, not only
branches and tags, are checked; `run-suite` says when the stamped tree is not HEAD's; git 2.32+.

### 0.2.0

The guard checks tag pushes, refuses a push that deletes REVIEW.md, treats an unreadable REVIEW.md as
critical instead of deadlocking, ignores user git settings that hid paths or trailers, counts submodule updates,
reads `a, b` as two globs, runs every `test:` line, reports a changed suite, and lints the rules (`check`). The
procedure commits before review, asks the go-ahead before pushes and one-way doors, and ships its own Standards and
Spec reviewer briefs.

### 0.1.1

Tests for the guard (with the known 0.1.0 holes as expected failures), this repo reviewed with its
own skill, and setup that no longer sets `core.hooksPath` over existing hooks.

## 0.1.0 (2026-10-23)

First release.

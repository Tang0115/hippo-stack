# I gave Claude Code a management team. Was that a mistake?

**HippoStack benchmark: technical report.** Tom Tang. Review draft, 28 December 2026.

![A boardroom full of hippos in suits watches a lone robot type at a desk.](assets/images/00-cover.png)

I built HippoStack because my own Claude allowance runs out, usually a day or two before I've finished the thing I was building. Garry Tan runs Y Combinator. I don't have a SpaceX badge either. I'd just finished a master's in Minnesota, and I know to the hour when my weekly limit resets.

So over Christmas I took the parts I liked from Garry Tan's gstack and Lauren Tan's pstack, gave Claude Code a cheap manager and some expensive specialists, and tested whether it saved anything. This report is the long version: every number, where it comes from, and what I can't vouch for. The X article tells the same story with fewer tables. Where the two disagree, this report wins. [Appendix F](#appendix-f-claim-ledger-and-errata) lists what a results audit on 28 December corrected.

> **Status: review draft.** All results are on final data. The run-level data rebuild byte for byte from the raw rows, and on my machine the charts rebuild byte for byte from the published data. Some items can't be checked from what survives. They're listed in [Known gaps](#known-gaps) and marked where they come up. Nothing here has been independently replicated.

## The short version

- **Plain Claude Code was the one to beat, and nothing beat it.** On 47 hard SWE-Bench Pro issues plain Claude Code (Opus 5.6, effort high) solved 46. pstack and HippoStack on Opus also solved 46, and nobody solved a task plain missed. On 19 RoadmapBench releases plain had the highest mean weighted reward (0.888) and the most full solves (16).
- **The extra structure cost money and time.** At API list prices an issue cost about $1.02 with plain, $2.20 with pstack, $2.23 with HippoStack on Opus and $9.55 with gstack. Most runs were on subscriptions, so these are estimates of what the meter would have said.
- **My cheap versions were cheap because they solved less.** The Haiku-led HippoStack versions cost about the same per issue as plain, solved 41 of 47, and finished 10 or 12 of 19 bigger jobs against plain's 16. On the rule I wrote down in advance for the issue benchmark, two of them are worse than plain.
- **The one job my pack won turned on one line of Rust.** Every Opus-written Diesel patch changed one feature gate, and the hidden test stopped compiling. Undo that line, or make the test say which method it means, and every patch passes. The official scores stand.
- **The management chain I'd designed never ran in the first comparison.** Haiku never called Opus in 66 runs, and no HippoStack lead in 264 runs picked the full-team lane.
- **Smaller models didn't do better with a pack either.** On Haiku 5.5 and Sonnet 5.6 every pack cost more than plain on the same model, and gstack was clearly worse on RoadmapBench's main measure.
- **Run the way their authors meant, none did clearly better than plain** (exploratory, four-hour round). They used about 2x (pstack), 5x to 14x (HippoStack) and 15x to 45x (gstack) plain's Claude tokens, depending on the task set.

The strongest caveat: I built one of the setups, and I gave each setup one go per task on public benchmarks with the network open. A one or two task difference is inside the noise.

## Contents

1. [I decided Claude needed middle management](#1-i-decided-claude-needed-middle-management)
2. [Meet the two Tans and a Tang](#2-meet-the-two-tans-and-a-tang)
3. [How I conducted the interviews](#3-how-i-conducted-the-interviews)
4. [Apparently, one bloke was enough](#4-apparently-one-bloke-was-enough)
5. [Perhaps everybody is good at different things](#5-perhaps-everybody-is-good-at-different-things)
6. [The intern who outsmarted everybody](#6-the-intern-who-outsmarted-everybody)
7. [I started having questions about the examiner](#7-i-started-having-questions-about-the-examiner)
8. [Where did all the money go?](#8-where-did-all-the-money-go)
9. [Close enough doesn't count](#9-close-enough-doesnt-count)
10. [Nobody was calling upstairs](#10-nobody-was-calling-upstairs)
11. [What happens when we hire cheaper employees?](#11-what-happens-when-we-hire-cheaper-employees)
12. [Does orchestration matter less as models get better?](#12-does-orchestration-matter-less-as-models-get-better)
13. [Fine, I'll run them the way their authors meant](#13-fine-ill-run-them-the-way-their-authors-meant)
14. [Would I still use HippoStack?](#14-would-i-still-use-hippostack)
15. [What I actually learned](#15-what-i-actually-learned)
16. [What I want to test next](#16-what-i-want-to-test-next)
17. [Limitations and fine print](#17-limitations-and-fine-print)

Appendices: [A. Inclusion sensitivity](#appendix-a-inclusion-sensitivity) · [B. Statistics](#appendix-b-statistics-planned-and-added-later) · [C. Cost method and rate card](#appendix-c-cost-method-and-rate-card) · [D. Data and reproduction](#appendix-d-data-and-reproduction) · [E. Figures](#appendix-e-list-of-figures) · [F. Claim ledger and errata](#appendix-f-claim-ledger-and-errata) · [G. References and credits](#appendix-g-references-and-credits) · [Known gaps](#known-gaps)

## What changed between experiments

There were three rounds on Opus 5.6, plus some earlier rounds on Opus 5.5 that I used for building, not for scoring. They differ in more than one way, so I never pool them.

| | Main round | Follow-up (models) | Four-hour round (as designed) |
|---|---|---|---|
| When (UTC) | Dec 21 to 26 | Dec 22 to 27 | Dec 27 |
| Counted results | 528: 8 setups × 66 tasks | 612 rows: 9 setups × 66, plus 18 rows of a stopped Cursor-pstack arm (610 in the primary view) | 223: 3 setups × 66, plus 25 for gstack |
| Question | Does a workflow beat plain on the same model? | Does a pack lift a smaller model toward its own plain? | What happens when each tool runs the way its author ships it? |
| Models | Opus 5.6 pinned everywhere, except v4g, v4j and v4k, which mixed Haiku, Sonnet, Fable and Opus by design | Every role pinned to Haiku 5.5 or Sonnet 5.6, plus pstack's Claude Code build on Opus | Each tool's own model choices. Codex as gstack's second reviewer |
| Effort | high | high | each tool's default (Claude Code's is medium) |
| Time limit | 90 min (SWE), 120 min (RB) | 90 / 120 min | 240 min |
| pstack | Cursor source tree | Claude Code build (`pstack-cc`) | Claude Code build, pstack's own defaults |
| gstack | 4 scripted prompts, no Codex, no ship step | same | all six stages, Codex on |
| HippoStack | v4g, v4g-opus, v4j, v4k | v4g files pinned to one model | full team requested, router fixed |
| Machines | home PC | PC and a cloud VM, split by task | cloud VM only |
| Preregistered? | Yes, with dated addenda | Arms and question yes, the rescue and interaction analyses no | Arms yes, stopping rule set mid-round |

The earlier rounds: a 48-run pilot on four fresh GitHub issues (Dec 14 to 15), two SWE-Bench Pro rounds on Opus 5.5 (Dec 17 to 20) and an 18-run RoadmapBench pilot on Opus 5.5 (Dec 21). I tuned HippoStack v4g and v4j on round two's SWE-Bench Pro losses. None of those rounds is scored here.

## How to read this report

- **Scores** are graded by each benchmark's own hidden tests. A full solve on RoadmapBench means a reward of 1. The main RoadmapBench measure is mean weighted reward, with each job counted equally.
- **Corrected grades.** I regraded failed and partial results on an idle machine and changed a grade only when two regrades agreed ([Chapter 3](#corrected-grades)). The official grade sits beside it in every CSV as `reward_official`.
- **Diagnostic checks** change a patch or a test to see what a grade measured. They never change a score.
- **Exploratory** marks anything I decided after seeing results: the routing simulation, the overhead breakdown, rescue and loss counts, the four-hour round's stopping rule.
- **Dollar figures are estimates.** I price recorded tokens at Anthropic's list prices ([Appendix C](#appendix-c-cost-method-and-rate-card)). Nobody paid these amounts per token.
- **Names.** HippoStack's internal name is tstack, so data files say `tstack-v4g` and so on. "pstack" alone means the Cursor source tree in the main round. `pstack-cc` is its Claude Code build.
- **Conflict of interest.** I built HippoStack. Claude helped me build it, the harness and this report. Where a finding flatters my pack I say how fragile it is.

---

## 1. I decided Claude needed middle management

![A hippo counts its last three coins while an adding machine keeps printing.](assets/images/01.png)

My co-founder Zin and I are building trmi, a place where you and your teammates work in the same live session with your coding agents. I've become quite particular about what an agent means when it says it's finished. If I ask for a dropdown fix, I'd like it to open the dropdown, then click somewhere else and check the thing closes, before it tells me it's done.

I'd been using two instruction packs for Claude Code that I liked a lot. Garry Tan's [gstack](https://github.com/garrytan/gstack) makes you think through what you're building before anybody writes code, and I liked the part where it interviews you. Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack) gave me ideas about what to do after something goes wrong: if I've explained a bug once, turn it into a check for next time.

Both of them chewed through my allowance. So I wrote down four complaints in my design notes:

1. The agent doesn't get smarter when it comes back to the same project.
2. gstack's testing feels like CI scripts, not a person using the app.
3. gstack's browser opens a visible Chrome window.
4. Model use is flat. Reviews go straight to the top model, when I wanted a company where the expensive model is consulted only at decision points.

HippoStack was my answer. Haiku 5.5 runs the routine work as a manager. Fable 5.2 plays CTO, Opus 5.6 plans and Sonnet 5.6 developers build and test. Every job ends with a short report on how I can check the work myself. Garry Tan, Lauren Tan, Tom Tang: I appear to have added a g.

This benchmark can only test complaint 4. Every run starts in a fresh container with an empty project notebook, the grader is a set of hidden unit tests rather than a person, and no task needed a browser. So nothing here says whether the notebook or the headless tester is any good.

A first check on the premise. In the main round pstack's estimated cost per SWE-Bench Pro run was 2.14 times plain's, and gstack's was 9.32 times on SWE-Bench Pro and 4.89 times on RoadmapBench ([`benchmark/NUMBERS.md`](benchmark/NUMBERS.md)). In an earlier Opus 5.5 round pstack had come out close to plain. "Token-heavy" fits gstack every time and pstack this time.

---

## 2. Meet the two Tans and a Tang

![A hippo pins a robot to an increasingly ambitious organisation chart.](assets/images/02.png)

**Question: what did each setup actually do in the runs, compared with what it was designed to do?**

Nine setups ran on Opus-class models across the first two rounds. Here they are as I intended them, and as the logs show they ran ([`benchmark/data/runs_main.csv`](benchmark/data/runs_main.csv) column `models`, plus transcript counts in the [claim ledger](benchmark/CLAIM_LEDGER.md)).

| Setup | What I meant | What the runs show |
|---|---|---|
| Plain Claude Code (`plain`) | One Opus 5.6 session, nothing installed | Exactly that. It used no helpers in any of its 66 runs |
| Plain + parallel agents (`plain-parallel`) | The same session, told to use helpers | An Opus lead plus 3 to 5 Opus helpers on SWE-Bench Pro and 3 to 7 on RoadmapBench: scouts, a tester, a requirements checker |
| gstack 1.113.1.0 (Garry Tan) | `/autoplan`, "Build it.", `/review`, `/qa` as four scripted turns | The Opus lead planned with 4 to 6 read-only reviewers, then wrote all the code itself. No Codex, no `/office-hours`, no `/gstack-ship` |
| pstack 0.15.51 (Lauren Tan), Cursor source tree | Lead designs, fresh `poteto-agent` developers write the code | Mostly that. The lead coded alone in 10 of 47 SWE-Bench Pro runs. Every role at high effort, where pstack's own default is xhigh. Review panels became Claude-only and none ran |
| HippoStack v4g | Haiku lead codes, Fable reviews, Opus steps in when it's hard | Haiku coded. Fable appeared in 54 of 66 runs. Opus appeared in 0 of 66 |
| HippoStack v4g-opus | v4g's files with every role on Opus | Opus did everything. Same instructions, different staff |
| HippoStack v4j | Haiku manager hands the code to a Sonnet developer | Haiku wrote the code itself in 15 of 47 SWE-Bench Pro runs and 1 of 19 RoadmapBench runs. One run used the Opus developer the rules allow for risky jobs |
| HippoStack v4k | Haiku forwards my exact words to one Opus developer, and a hook keeps it out of the code | Opus wrote the code in 45 of 47 SWE-Bench Pro runs and 19 of 19 RoadmapBench runs. Haiku coded in the other two, both Navidrome |
| pstack-cc (follow-up) | pstack's Claude Code build, at high effort | Same shape as Cursor pstack. 1 developer in most SWE-Bench Pro runs, up to 4 on RoadmapBench, none in 11 of 47 and 2 of 19 |

The headline design of HippoStack was a Fable CTO, an Opus manager and Sonnet developers. In the first two rounds it never ran. I read the lane each lead declared in all 264 HippoStack runs of the main round: 215 solo, 5 fast, 44 with no lane line, and none on the full chain. The router sends anything up to about 30 files to one session, and every job here fit.

Two fairness points before any result. First, gstack and pstack did not run the way their authors would run them. I left out gstack's opening interview, its shipping step and its Codex reviewer, and I answered every approval gate with one fixed sentence. I loaded pstack from its Cursor tree at a lower effort than its default. [Chapter 13](#13-fine-ill-run-them-the-way-their-authors-meant) runs all three again as shipped. Second, v4g, v4j and v4k differ from plain in model as well as workflow. A v4g loss can't be pinned on the workflow alone. That's why v4g-opus exists.

The four diagrams below describe the first round only. A blue box is whoever wrote the code. A grey dashed box is part of the design that didn't run, with the reason on it. They're drawn from my configuration notes and the run files, so treat the counts on them as of that round.

![Plain Claude Code: one Opus session reads the code, writes the change, runs the tests and decides when it's done.](benchmark/charts/c2_how_plain.png)

*Figure 1. Plain Claude Code in the main round. Here's the entire org chart for the bloke I was trying to beat. Source: [`benchmark/analysis/diagrams.py`](benchmark/analysis/diagrams.py).*

![gstack in the main round: four scripted turns of one Opus session, with plan reviewers during /autoplan and the interview, ship step and Codex reviewer greyed out.](benchmark/charts/c2_how_gstack.png)

*Figure 2. gstack as I first ran it: four prompts, one Opus session writing all the code. The six-stage version with Codex is in Chapter 13.*

![pstack: the lead designs the change and checks it, while fresh developer agents write the code.](benchmark/charts/c2_how_pstack.png)

*Figure 3. pstack's shape. The diagram follows the Claude Code build. The Cursor tree in the main round splits the work the same way.*

![HippoStack in the first round: a Haiku manager, three ways to staff the job, and the full management chain greyed out because no run used it.](benchmark/charts/c2_how_hippostack.png)

*Figure 4. HippoStack in the first round. The grey box is the management chain I'd spent most of my time describing to people. No run in that round used it.*

---

## 3. How I conducted the interviews

![A hippo referee starts three robots in separate shipping containers.](assets/images/03.png)

**Question: what exactly ran, and what counted as finished?**

### Tasks

**SWE-Bench Pro (Scale AI), V2, the HARD-51 subset.** I took Scale's 51 hardest public tasks and removed 4 that had open upstream defect reports, before any run. That leaves 47 issue-sized fixes in real projects. A task counts as solved only if every required hidden test passes.

**RoadmapBench (UniPat-AI).** I picked 20 tasks by a fixed rule written before any run: sort by slug, take the first task of each of the 17 projects, then the second task of the first three projects (dsl, fal, fbr). Before letting any setup near them I ran each task's reference solution through the grader. ruf-0.12.0's own solution failed, so it went, leaving 19 jobs that look like "implement a chunk of the next release". Each job is graded with a weighted reward from 0 to 1.

The two lists are different animals. The median reference patch changes 212 lines on SWE-Bench Pro and 4,273 on RoadmapBench ([`benchmark/data/task_complexity.csv`](benchmark/data/task_complexity.csv), counts only). A few thousand lines can be a regenerated file, so I don't treat that as a difficulty score.

Please don't put my 47 next to anybody's full-benchmark score. It's a subset, single runs, on my machines.

### Protocol

- **Isolation.** Each run had one container from the task's own image (2 CPUs, 6 GB, 10 GB for three large images) and a fresh Claude config home holding only that setup's files. Plain Claude couldn't pick up my instructions by accident, which would have been a spectacularly embarrassing way to get a tie. Hidden tests went into a separate, new container at grading time.
- **Claude Code 2.1.354** in every PC and VM run folder, `bypassPermissions`, with WebFetch and WebSearch removed from the tool list. I checked the init event of every run folder for both.
- **Network on.** I didn't restrict it, and agents did install packages from PyPI and crates.io. In a sample of six tasks, at least one run reached github.com. A scan for upstream pull-request and commit links in the SWE-Bench Pro runs found none. The same scan couldn't match RoadmapBench task names, so RoadmapBench has no leak scan. These are public projects, and I can't tell you what any model saw in training.
- **One fixed reply.** When a run ended on a question, the harness answered "Go with your recommendation. Don't push, deploy or open PRs." up to three times per prompt. That's my whole side of the conversation, and it comes back to bite me in Chapter 13.
- **Caps.** 90 minutes per SWE-Bench Pro run and 120 per RoadmapBench run in the first two rounds, 240 in the four-hour round. Every capped run in the data stopped within 30 seconds of its cap.
- **Order.** Tasks ran in a seeded shuffle (LCG, seed 20261217). Setups were shuffled within each task. Up to 3 to 6 runs shared the PC at once.
- **Machines.** The main round ran on my PC (Linux Docker under WSL). The follow-up added a cloud VM. I moved whole tasks, never single setups, by a rule written before each batch started. In the final data 14 small-model SWE-Bench Pro tasks ran on the PC and 33 on the VM, and every small-model RoadmapBench run, every pstack-cc run and the whole four-hour round ran on the VM. pstack-cc against plain is therefore a cross-machine comparison.

### Retries and the chosen attempt

I mostly gave everybody one go. The rule said infrastructure failures (API errors, usage limits) get rerun, and anything a setup does to itself counts.

The PC overloaded and stalled on disk for long stretches on Dec 24 and 25. I fixed a cap-rerun list on Dec 25, after all main first-try rewards were logged: rerun every capped run that overlapped the overload window or saw at least one minute of 5-minute IO full-stall above 20%. That gave 17 reruns in the main round (3 SWE-Bench Pro, 14 RoadmapBench, the last 4 graded on Dec 26) and 2 in the follow-up. The rerun stands even when the first try scored better. Two gstack reruns did score lower: mko-3.0.0 went from 0.875 to 0.625 and prm-5.0.0 from 0.875 to 0. Two reruns scored higher: gstack on opt-2.0.0 (0.75 to 1) and pstack on dsl-2.2.0 (0 to 1).

I applied that rule once, to the Dec 25 list. Checking the PC's IO log afterwards, 9 later capped runs met the same threshold and weren't rerun: 3 Opus-class RoadmapBench runs and 6 small-model SWE-Bench Pro runs. Eight of the nine had already passed, so a rerun could only have lowered them. [Appendix A](#appendix-a-inclusion-sensitivity) shows every count with the first tries put back.

In the follow-up, 11 small-model runs from the overload window were set aside and rerun regardless of result (8 runs on element-web-772df302, 3 on vbt-1.1.0). The main setups in that window were rerun only if capped. Those two groups were treated differently, and I've shown both in Appendix A.

### Measures and the statistics I planned

The preregistrations are published unchanged in [`benchmark/docs/preregistration/`](benchmark/docs/preregistration/). Here's what they fixed in advance and what I added later.

- **SWE-Bench Pro** (written Dec 17, carried into the Opus 5.6 round): primary measure is resolve rate. HippoStack minus each of plain, pstack and gstack, with a paired bootstrap over tasks (10,000 resamples). "A difference is claimed only if its interval excludes 0." The same document also says gaps under about 15 points will be reported as no clear difference. Those two sentences disagree for any gap that's real but small, and v4g and v4j land exactly there.
- **RoadmapBench** (written Dec 20): primary is mean reward per setup, compared per task with plain, and "with 20 tasks, differences under ~0.1 mean reward are reported as no clear difference". Secondary: full solves, cost and time.
- **Added after the fact:** exact McNemar tests on solved tasks, Wilcoxon signed-rank tests on reward, Holm correction over the 7 comparisons with plain on each benchmark, Wilson intervals, and a 4,000-resample bootstrap with seed 20261226. I used them through the first drafts without labelling them as later choices. That was a mistake, and the [deviation table in Appendix B](#appendix-b-statistics-planned-and-added-later) now lists it.

So every results chapter gives the preregistered rule first and the later tests second.

### Corrected grades

![A hippo slumps beside a stack of papers while a robot reads another submission.](assets/images/08.png)

There are two ways to give an agent another chance. You can hand it the problem again and collect a different patch. Or you can leave the patch alone and press the button on the grader again. This section is about the second kind only. Changing a patch or a test is a third thing, kept for the diagnostic checks in Chapters 6 and 7.

On Dec 26 a small load check suggested that the grades of identical patches moved with machine load. I wrote a rule before rebuilding any result with it ([`PREREG-56.md`](benchmark/docs/preregistration/PREREG-56.md), Dec 27 01:15Z). Regrade every failed or partial grade on the idle PC. Regrade a second time wherever the first regrade differed. Change the grade only if both regrades agree on the same new value. Passes are not regraded.

What happened ([`benchmark/data/corrected_grades.csv`](benchmark/data/corrected_grades.csv), [`benchmark/data/regrade_logs/`](benchmark/data/regrade_logs/)):

- 200 grades were failed or partial in the main and follow-up rounds. **197 were regraded.** Three late Sonnet runs on the VM missed the list because they finished after it was copied (spc-3.1.0 pstack-cc-sonnet, ansible-de5858f4 gstack-sonnet, tutanota-f373ac38 gstack-sonnet). All three are non-plain, so leaving them can't have narrowed any gap to plain.
- 12 regrades differed from the official grade. The second regrade agreed on 11, all fail or partial to full pass. On pyg-1.6.3 (gstack-haiku) the second regrade disagreed, so the official 0.667 stands.
- The 11 changes: 6 HippoStack (v4j 1, v4k 2, tstack-haiku 2, tstack-sonnet 1), 2 gstack, 2 plain-parallel and 1 pstack-cc-haiku. None went to plain on any model.
- In the four-hour round all 24 failed or partial grades were regraded once and all 24 matched.
- The Dec 26 load check is the only time passes were regraded: 12 passing grades on one task (flipt-524f2773), and all 12 stayed passes. That's one task, so the question of how many original passes would survive a regrade stays open.

| Round | Benchmark | Task | Setup | Official | Regrade 1 | Regrade 2 | Final |
|---|---|---|---|---|---|---|---|
| main | RB | ktx-0.10.0 | gstack | 0.909 | 1 | 1 | 1 |
| main | RB | ktx-0.10.0 | plain-parallel | 0.818 | 1 | 1 | 1 |
| main | SWE | flipt-2ca5dfb3 | gstack | 0 | 1 | 1 | 1 |
| main | SWE | flipt-524f2773 | plain-parallel | 0 | 1 | 1 | 1 |
| main | SWE | flipt-524f2773 | v4j | 0 | 1 | 1 | 1 |
| main | SWE | flipt-524f2773 | v4k | 0 | 1 | 1 | 1 |
| main | SWE | webclients-715dbd4e | v4k | 0 | 1 | 1 | 1 |
| follow-up | SWE | element-web-66d0b318 | tstack-haiku | 0 | 1 | 1 | 1 |
| follow-up | SWE | element-web-772df302 | tstack-haiku | 0 | 1 | 1 | 1 |
| follow-up | SWE | flipt-524f2773 | pstack-cc-haiku | 0 | 1 | 1 | 1 |
| follow-up | SWE | flipt-524f2773 | tstack-sonnet | 0 | 1 | 1 | 1 |
| follow-up | RB | pyg-1.6.3 | gstack-haiku | 0.667 | 0.778 | 0.667 | 0.667 |

The rule only ever regraded failures, so it can only help the setups that failed more. That's most setups other than plain, mine included. Two paired results crossed p = 0.05 uncorrected because of it: McNemar for v4j on SWE-Bench Pro and for gstack on RoadmapBench went from 0.031 to 0.062. gstack's RoadmapBench Wilcoxon went from 0.016 to 0.031. No Holm-corrected conclusion changed. I suspect machine load caused the original fails, but I haven't shown it.

### Decisions I made after seeing results

I changed v4g after diagnosing three SWE-Bench Pro issues it had lost in the earlier Opus 5.5 round (openlibrary-b67138b3, openlibrary-322d7a46, ansible-c1f2df47). I built v4j from that round's losses on the same 47 issues. I wrote v4k after about 128 main-round SWE-Bench Pro results were in, and made its last effort changes after 18 of v4j's 19 RoadmapBench results had finished. I added plain-parallel after noticing plain had used no helpers in 25 of 25 runs. I fixed the cap-rerun list after all main first-try rewards were logged.

The consequence: on SWE-Bench Pro, v4j and v4k are tuned on the test, and three of v4g's issues are too. RoadmapBench is fresh for all of them. If anyone in this experiment had a peek at the exam, it was me.

---

## 4. Apparently, one bloke was enough

![A lone robot jogs past a committee of robots carrying a single file.](assets/images/04.png)

**Question: did any setup solve more than plain Claude Code on the same model?**

No. On SWE-Bench Pro, plain solved 46 of 47. pstack and HippoStack v4g-opus also solved 46, and no setup solved an issue plain missed. On RoadmapBench, plain had the highest mean reward and the most full solves.

### SWE-Bench Pro, 47 tasks, main round

| Setup | Solved | Rate (95% Wilson) | Est. $/run | Cost vs plain | Time vs plain | Plain only / setup only | Preregistered rule: diff vs plain (95% bootstrap, 10k) | McNemar p (Holm), added later |
|---|---|---|---|---|---|---|---|---|
| Plain Claude Code | 46 | 98% (89–100) | $1.02 | 1x | 1x | – | – | – |
| Plain + parallel agents | 45 | 96% (86–99) | $3.99 | 3.89x | 1.69x | 1 / 0 | not a HippoStack comparison | 1.000 (1.000) |
| pstack (Cursor tree) | 46 | 98% (89–100) | $2.20 | 2.14x | 1.48x | 0 / 0 | not a HippoStack comparison | 1.000 (1.000) |
| gstack | 43 | 91% (80–97) | $9.55 | 9.32x | 3.84x | 3 / 0 | not a HippoStack comparison | 0.250 (1.000) |
| HippoStack v4g | 41 | 87% (75–94) | $1.00 | 0.97x | 1.13x | 5 / 0 | −10.6 pts (−19.1 to −2.1), **excludes 0** | 0.062 (0.438) |
| HippoStack v4g-opus | 46 | 98% (89–100) | $2.23 | 2.17x | 1.12x | 0 / 0 | 0.0 (no discordant task) | 1.000 (1.000) |
| HippoStack v4j | 41 | 87% (75–94) | $1.00 | 0.97x | 1.43x | 5 / 0 | −10.6 pts (−21.3 to −2.1), **excludes 0** | 0.062 (0.438) |
| HippoStack v4k | 45 | 96% (86–99) | $1.54 | 1.51x | 1.36x | 1 / 0 | −2.1 pts (−6.4 to 0.0) | 1.000 (1.000) |

Sources: [`benchmark/NUMBERS.md`](benchmark/NUMBERS.md) and [`benchmark/derived/audit_stats.md`](benchmark/derived/audit_stats.md) sections 1 and 3. Time is mean wall time per run. Dollars are estimates at list price, cache writes at 1.5x input.

Read the preregistered column honestly. By the rule I wrote down, v4g and v4j are worse than plain, and worse than pstack too (−10.6 points, interval −21.3 to −2.1 for v4g). By the 15-point sentence in the same document they're "no clear difference". I'd rather tell you both than pick. On the 44 issues I didn't tune v4g on, it solved 40 against plain's 43. On its 3 tuning issues it solved 1.

A tie in counts is not a tie in skill. pstack and v4g-opus solved exactly the same 46 issues as plain, and with 47 issues a Newcombe paired interval for that difference still runs from −8.3 to +8.3 points.

### RoadmapBench, 19 tasks, main round

| Setup | Mean reward (primary) | Full solves | Diff vs plain (95% bootstrap, 10k) | Under the 0.1 band? | Wilcoxon p (Holm), added later | Est. $/run | Cost vs plain | Time vs plain |
|---|---|---|---|---|---|---|---|---|
| Plain Claude Code | 0.888 | 16 | – | – | – | $4.58 | 1x | 1x |
| Plain + parallel agents | 0.851 | 15 | −0.037 (−0.111 to 0.000) | yes | 1.000 (1.000) | $12.11 | 2.64x | 1.52x |
| pstack (Cursor tree) | 0.861 | 14 | −0.027 (−0.071 to 0.000) | yes | 0.500 (1.000) | $9.06 | 1.98x | 1.33x |
| gstack | 0.763 | 11 | −0.125 (−0.248 to −0.035) | **no** | 0.031 (0.219) | $22.40 | 4.89x | 2.83x |
| HippoStack v4g | 0.778 | 10 | −0.110 (−0.256 to +0.056) | **no** | 0.117 (0.703) | $2.40 | 0.52x | 1.00x |
| HippoStack v4g-opus | 0.853 | 14 | −0.036 (−0.091 to 0.000) | yes | 0.500 (1.000) | $6.03 | 1.32x | 1.13x |
| HippoStack v4j | 0.773 | 12 | −0.116 (−0.294 to +0.065) | **no** | 0.234 (1.000) | $2.67 | 0.58x | 0.97x |
| HippoStack v4k | 0.876 | 15 | −0.012 (−0.035 to 0.000) | yes | 1.000 (1.000) | $7.98 | 1.74x | 1.72x |

gstack, v4g and v4j are past the 0.1 band, so by the preregistration's own wording they aren't reported as "no clear difference". gstack's interval excludes zero. v4g's and v4j's include it.

The added tests say the same thing more quietly. gstack's Wilcoxon p of 0.031 is the smallest two-sided value possible with 6 non-zero differences, all of them negative. With 7 comparisons on each benchmark, Holm turns it into 0.219. None of the 14 comparisons clears a Holm-corrected 0.05 on its primary measure. I picked that correction after the fact, so I'd weigh the preregistered column more.

pstack's Claude Code build ran later, on the VM, at high effort ([`benchmark/data/summary_small.json`](benchmark/data/summary_small.json), `opus_pstack_cc`). It solved 44 of 47 and 13 of 19 (mean reward 0.849), against plain's 46 and 16 on the PC, at an estimated $1.94 and $10.22 per run. Machine and date changed along with the files, so I don't read the gap as the build's fault. The three pstack rows in this report are separate experiments and I keep them apart: Cursor tree, PC, high effort (46 and 14). Claude Code build, VM, high effort (44 and 13). Claude Code build, VM, pstack's own defaults in Chapter 13 (46 and 14).

Plain's misses all landed on tasks with grading problems: openlibrary-7cbfb812 on SWE-Bench Pro, and dsl-2.1.0, mko-3.0.0 and plr-1.0.0 on RoadmapBench. Chapters 6 and 7 go through them. That holds for the main round only. Plain Haiku and plain Sonnet missed 21 tasks between them.

![Bar chart: SWE-Bench Pro tasks solved by each of the eight main-round setups, out of 47. Plain, pstack and HippoStack v4g-opus solved 46.](benchmark/charts/c4_accuracy_swe.png)

*Figure 5. SWE-Bench Pro, main round, 47 tasks, one run each, corrected grades. Labels with v4 are HippoStack versions. I kept changing who was allowed to touch the code.*

![Bar chart: RoadmapBench mean weighted reward and full solves for the eight main-round setups, out of 19 tasks.](benchmark/charts/c4_accuracy_rb.png)

*Figure 6. RoadmapBench, main round, 19 tasks. Bars are mean weighted reward (the primary measure), labels give full solves.*

![Matrix of SWE-Bench Pro tasks solved by the row setup and missed by the column setup, for every pair of setups.](benchmark/charts/c5_pairwise_swe.png)

*Figure 7. SWE-Bench Pro, pairwise. Each cell counts issues the row solved and the column missed. Read down the plain column: all zeros. The two extra passes I got by changing the fake database in Chapter 7 are not in this table.*

![Matrix of RoadmapBench full solves by the row setup that the column setup missed, for every pair of setups.](benchmark/charts/c5_pairwise_rb.png)

*Figure 8. RoadmapBench, pairwise full solves. Plain finished five that gstack missed, and the reverse count is zero. These are full solves, while the primary test uses weighted reward.*

---

## 5. Perhaps everybody is good at different things

**Question: could a perfect dispatcher, picking the right setup for each task, have beaten plain?**

Hardly. Try this if you ever run one of these comparisons: hide the column that says how many tasks each setup finished, and look only at the task rows.

| | SWE-Bench Pro (47) | RoadmapBench (19) |
|---|---|---|
| Solved by all 8 setups | 34 | 7 |
| Solved by none | 1 (openlibrary-7cbfb812) | 2 (mko-3.0.0, plr-1.0.0) |
| Solved by exactly one | none | none |
| Solved by some setup but not plain | none | 1 (dsl-2.1.0, by v4g and v4j) |
| Perfect picker | 46, same as plain | 17, against plain's 16 |

On SWE-Bench Pro a perfect picker who knew in advance which team would pass each test would come home with the same 46 fixes plain got on its own. On RoadmapBench the picker gains exactly one job, Diesel, and the next chapter shows what that one was worth. On weighted reward the RoadmapBench picker would average 0.941 against plain's 0.888.

With one run per task I can't separate "good at different things" from run-to-run luck. The Diesel repeats in Chapter 6 test that for one task.

![Heatmap of reward per task and setup for the 13 SWE-Bench Pro issues where at least one setup missed. The 34 issues every setup solved are left off.](benchmark/charts/c5_heatmap_swe.png)

*Figure 9. SWE-Bench Pro, the 13 issues where somebody missed. I've left off the 34 rows where everybody got a tick. Look for the empty row beside Open Library. Data: [`benchmark/charts/data/c5_heatmap_swe.csv`](benchmark/charts/data/c5_heatmap_swe.csv).*

![Heatmap of weighted reward for all 19 RoadmapBench jobs and eight setups. Diesel's dsl-2.1.0 row is the only one where a setup beats plain.](benchmark/charts/c5_heatmap_rb.png)

*Figure 10. RoadmapBench, all 19 jobs, one row each. Each square is a separate attempt and the numbers are the benchmark's weighted scores. Diesel is the only extra full solve available beyond plain.*

![Bar chart of how many setups solved each task, for both benchmarks.](benchmark/charts/c5_coverage.png)

*Figure 11. How many of the eight setups solved each task. The tiny bit of extra coverage on the bigger jobs is Diesel. Official results.*

---

## 6. The intern who outsmarted everybody

![A bespectacled hippo examines a tiny switch on a grading machine.](assets/images/06.png)

**Question: why did the only job where HippoStack beat plain go the way it did?**

The job was dsl-2.1.0, a release of Diesel, the Rust database library. HippoStack v4g (Haiku wrote the code) and v4j (Sonnet wrote it) scored 1. Every setup where Opus wrote the code scored 0.

### What happened

- **One line.** Every failing patch changed the feature gate on `QueryDsl::distinct_on` in `diesel/src/query_dsl/mod.rs` from `postgres` to `postgres_backend`. The task asks for `distinct_on` to work with `postgres_backend`, so I can see why. Neither passing patch touched it.
- **The clash.** The hidden test brings two traits with a `distinct_on` method into scope and calls `.distinct_on(...)` as a method. The grader builds with `postgres_backend` and without the full `postgres` feature. With the gate moved, both traits apply and Rust reports an ambiguous method (E0034).
- **One error, zero marks.** The whole test crate fails to compile, so all 14 hidden tests score 0. That includes the MySQL upsert and filter parts of the job, which have nothing to do with that line and carry 5 of the 7 weight.
- **Who moved it.** All 8 attempts coded by Opus 5.6 in the main round made or planned the change. Both non-Opus coders left it alone.

### What upstream did

I checked Diesel's own history on GitHub. Commit [`721ec81e1`](https://github.com/diesel-rs/diesel/commit/721ec81e10981b3cc7076e2d73812b5c54bf4fa3) by aumetra, dated 9 June 2023 and titled "Enable `distinct_on` with `postgres_backend`", makes exactly this one-line change. Diesel 2.1.0 (released 26 May 2023, the version this task is built on) has the `postgres` gate. The next release, 2.1.1 (25 August 2023), already has `postgres_backend`, and 2.2.0 contains the commit. So the Opus patches made the change the maintainers shipped one release later.

The compatibility cost is narrow. The change only bites code that builds with `postgres_backend` but not `postgres`, brings the `methods` trait into scope directly and uses method-call syntax. With the full `postgres` feature the same imports would already collide before the change. The hidden test sits squarely in that corner. Whether a library should support that exact combination is a fair question for the person who asked for the feature. It isn't a question these tests can settle.

### The two diagnostic checks

These never change a score. The official result stays v4g 1, v4j 1, everyone else 0 ([`benchmark/data/dsl_counterfactuals.csv`](benchmark/data/dsl_counterfactuals.csv)).

- **Check A, gate line undone.** Take each patch that changed the gate, revert only that line, grade against the original hidden test. All 7 Opus-written patches pass, counting an earlier capped attempt I'd set aside. As a control, plain's patch sent through the same pipeline without the revert still fails.
- **Check B, test made explicit.** Put the patches back exactly as written and grade them against a copy of the hidden test in which the four `distinct_on` calls are rewritten in fully qualified form (8 lines out, 6 in, counting a 2-line comment). The assertions are untouched. All 9 patches pass, including the two original winners. The reference solution still passes and an empty patch still fails, so the edited test still separates a solution from no solution.
- **A fault in my own tooling.** The first version of the revert script left a hunk with only context lines in two patches, `git apply` rejected them, and the fallback applied them only in part. Both scored 0 for a harness reason. Version 2 drops such hunks and is byte-identical on the other five patches. Both were regraded after `git apply --check` passed, and both scored 1. Only version 2 is reported.

![Grid of the dsl-2.1.0 patches against three conditions: official score, gate line undone, and the explicit test. Every Opus patch scores 0 officially and 1 under both checks.](benchmark/charts/c6_dsl_counterfactuals.png)

*Figure 12. dsl-2.1.0, diagnostic only. Official score and both checks for every patch, with controls. The original Diesel scores stand. Changing the exam to award myself marks would be a bit rich.*

### Did it recur?

I ran the task five more times each for plain, v4g and v4g-opus, with the same image, harness, models, effort and 120-minute cap ([`benchmark/data/dsl_repeats.csv`](benchmark/data/dsl_repeats.csv)). These are exploratory, not benchmark runs.

| Setup | Solved in 5 | Failed runs that moved the gate | Failed runs passing check A | Failed runs passing check B |
|---|---|---|---|---|
| plain | 0 | 5 of 5 | 5 of 5 | 5 of 5 |
| HippoStack v4g | 4 | 0 of 1 | not applicable | 0 of 1 |
| HippoStack v4g-opus | 1 | 4 of 4 | 4 of 4 | 4 of 4 |

So I could reproduce my favourite result (Fisher's exact test, uncorrected: v4g against plain p = 0.048, v4g against v4g-opus p = 0.21). v4g's one failed repeat is a real defect: a different ambiguous call, on `filter`, that also stops the crate compiling.

Then I checked the other rounds, because "Opus moves the line and the cheap models don't" is a story I'd have liked to tell. Across every dsl-2.1.0 patch I could read, Opus-coded attempts moved the gate in all but one (a v4g-opus repeat that left it alone and passed). Sonnet moved it in 3 of 5 and Haiku in 0 of 10. The three four-hour-round runs on this task (plain, pstack and HippoStack's full team) moved it too and scored 0. All three Sonnet-coded pack runs in the follow-up moved it and got the same zero. The three Haiku pack runs scored 0 for other reasons (two the `filter` ambiguity, one a missing type). Plain Haiku and plain Sonnet left the line alone and scored 1.

Here's what I think it shows. A broader change met a narrow test. The cheaper coders tested inside the repository's own harness with the full `postgres` feature, where the old gate already exposes the method, so they never hit the problem. Their patches were also smaller (+389 and +437 lines in `diesel/src`, against +571 to +666). I'd have a hard time calling that superior engineering. Under the explicit test plain passes 5 of 5.

Take Diesel out and HippoStack's RoadmapBench deficits grow. v4g goes from −0.110 to −0.171 against plain and v4j from −0.116 to −0.178. The other setups move by at most 0.007 ([`benchmark/derived/diagnostic_exclusions.md`](benchmark/derived/diagnostic_exclusions.md)). The one result that flatters my pack is also its most fragile.

---

## 7. I started having questions about the examiner

![A robot marks a sheet of paper next to a sealed envelope.](assets/images/07.png)

**Question: were the other misses real misses?**

After Diesel I got suspicious of the grader. These are the four tasks that decided every miss plain Opus had in the main round. I'm leaving all four in the scores. If I started deciding which tests deserved to count after seeing who lost, I'd be both a contestant and the appeals committee.

| Task | Official result | What I found | Evidence |
|---|---|---|---|
| plr-1.0.0 (RoadmapBench, Polars) | 0 for every setup in every round | The grading environment ships Polars 0.20.31. The grader runs `pip install -e .` at the repository root, where there's no package file, with its output thrown away, so the install fails quietly and the tests import the preinstalled copy. You could spend two hours on the source and the examiner would mark a copy you'd never touched. The reference script installs Polars 1.0.0, which is why it passed my pre-run check. In a local run against the 1.0.0 wheel the hidden tests passed 51 of 51 | Task Dockerfile, test and solution scripts (described, not published) · all 8 main grade logs · local reproduction in my analysis notes, no saved run log |
| openlibrary-7cbfb812 (SWE-Bench Pro) | 0 for every setup, each 4 of 8 required tests | All eight put a database write inside a transaction, a normal web.py idiom. The fake database in the test has no `transaction()` method. With a no-op `transaction()` added to the fake in my own copy of the setup, v4j and v4k passed 8 of 8. The other six, plain included, still failed on further details of the fake | Patches and grade logs · local harness, no saved run log |
| mko-3.0.0 (RoadmapBench) | Best score 0.875 in every round | One hidden test expects an existing function to take two arguments. The task text says existing APIs stay unchanged, and every setup kept the old signature. A circular import already in the base repository explains the 0.625 scores | Task text · scores in all three rounds |
| dsl-2.1.0 (RoadmapBench) | 1 for v4g and v4j, 0 for the rest | Chapter 6 | Chapter 6 |

The Polars case got past my own sanity check. I'd confirmed that the answer key passed and an empty submission failed. I hadn't confirmed the examiner was reading anybody's answers. Next time the grader prints the path of the module it imported.

Open Library made me slow down in the other direction. A paragraph ago I was ready to blame the examiner for everything. With the fake fixed, six setups still had problems.

Removing dsl-2.1.0 and plr-1.0.0 as a diagnostic widens the gaps to plain rather than closing them: v4g −0.182, v4j −0.188, gstack −0.139, the rest within 0.004 of before ([`benchmark/derived/diagnostic_exclusions.md`](benchmark/derived/diagnostic_exclusions.md)).

Other things a sceptic should know about the examiner:

- Some RoadmapBench images were built by compiling the reference version and resetting the source, so compiled artefacts of the solution remain on disk. I haven't checked whether any agent used them.
- dsl-2.1.0 scores fractional credit inside a phase. mko-3.0.0 and plr-1.0.0 score each phase pass or fail. I believe the other 16 are like the latter but haven't verified it, so "share of tests passed" is exact only for Diesel-style tasks.

---

## 8. Where did all the money go?

![Four robots sit on a bench, each reading its own copy of the same red book.](assets/images/05.png)

**Question: what did each setup cost per solved task, including the failures, and where did the extra go?**

### Cost per solve

Every dollar here is an estimate: recorded tokens priced at Anthropic's list prices ([Appendix C](#appendix-c-cost-method-and-rate-card)). Most runs used a flat Claude subscription, and some early ones an organisation API key. Cost per solve is the estimated cost of every counted run, failures included, divided by full solves.

| Setup | SWE $/solve (95% bootstrap) | RB $/solve (95% bootstrap) | RB $/solve with set-aside first tries | RB $/solve, cache writes priced by TTL |
|---|---|---|---|---|
| Plain Claude Code | $1.05 (0.92–1.18) | $5.44 (3.56–8.26) | $6.63 | $6.06 |
| Plain + parallel agents | $4.16 (3.75–4.61) | $15.34 (9.89–23.66) | $15.34 | $14.68 |
| pstack (Cursor tree) | $2.24 (1.95–2.57) | $12.30 (8.09–19.78) | $16.13 | $12.42 |
| gstack | $10.44 (8.92–12.12) | $38.68 (27.39–64.54) | $53.15 | $41.48 |
| HippoStack v4g | $1.14 (0.92–1.41) | $4.56 (2.86–8.64) | $4.56 | $4.29 |
| HippoStack v4g-opus | $2.28 (2.05–2.52) | $8.19 (5.78–12.44) | $10.44 | $8.79 |
| HippoStack v4j | $1.14 (0.82–1.50) | $4.22 (3.16–6.09) | $4.22 | $3.88 |
| HippoStack v4k | $1.61 (1.29–1.99) | $10.11 (6.68–15.68) | $10.11 | $9.03 |
| pstack-cc (VM, follow-up) | $2.07 | $14.94 | – | not re-priced |

Sources: [`benchmark/NUMBERS.md`](benchmark/NUMBERS.md), [`benchmark/derived/audit_stats.md`](benchmark/derived/audit_stats.md) section 5, [`benchmark/derived/cache_ttl_main.md`](benchmark/derived/cache_ttl_main.md).

Three things about this table:

1. **Set-aside first tries are real money.** The counted figure leaves out the 17 capped first tries I reran. Put them back and plain's RoadmapBench cost per solve goes from $5.44 to $6.63, and gstack's from $38.68 to $53.15. At one point mid-run I had gstack down for ten bigger jobs. After the regrades it finished eleven.
2. **My cheap versions aren't shown to be cheaper per solve.** v4j's $4.22 against plain's $5.44 on RoadmapBench looks nice. Resampling the 19 jobs, the ratio is 0.78 with an interval from 0.47 to 1.34. On SWE-Bench Pro v4g and v4j come out slightly above plain. And the RoadmapBench figure counts Diesel as a v4g and v4j solve. Score Diesel by check B and plain's figure drops to $5.12.
3. **The cache-write assumption was wrong, and fixing it helps my pack.** I priced every cache write at 1.5x the input rate because I thought the transcripts didn't say which cache lifetime was used. They do. Lead sessions write 1-hour cache (2x input), subagents write 5-minute cache (1.25x). Priced properly, plain-heavy setups get dearer and delegating setups cheaper. On SWE-Bench Pro that flips plain and v4g: $1.19 against $1.06 per solve. The intervals still overlap. I've kept 1.5x as the headline because I only have the split for the main round, and mixing rules across rounds would be worse. Both are in the table so you can see which way it cuts.

I'd underpriced my cheap employees the first time, too. Haiku 5.5 charges a higher rate for prompts over 100,000 tokens, and cached tokens count toward that length. I'd applied the lower card to everything and priced Haiku cache reads at half the list price. Priced per request, 43.5% of all Haiku requests in counted runs (12,772 of 29,362) were over the line. Plain Haiku's RoadmapBench cost per solve went from $0.41 to $2.30. $15.55 of that rise is the long-prompt card and $1.47 the cache-read fix. Same patches. I got the arithmetic wrong.

![Bar chart of estimated API cost per solved SWE-Bench Pro issue for each setup, failures included, with bootstrap intervals.](benchmark/charts/c4_cost_per_solve_swe.png)

*Figure 13. SWE-Bench Pro, estimated cost per solved issue, failures included, 47 tasks, list prices with cache writes at 1.5x. Plain came to $1.05 per fix and v4g to $1.14. They're close enough that I wouldn't pick between them on price alone.*

![Bar chart of estimated API cost per full solve on RoadmapBench for each setup, failures included, with bootstrap intervals.](benchmark/charts/c4_cost_per_solve_rb.png)

*Figure 14. RoadmapBench, estimated cost per full solve, failures included, 19 tasks. Set-aside first tries are not in these bars (see the table).*

![Scatter of SWE-Bench Pro solve rate against estimated cost per run for each setup.](benchmark/charts/c4_scatter_swe.png)

*Figure 15. SWE-Bench Pro, solve rate against estimated cost per run. Follow the three dots at 46 of 47 across the page. The gap between them is what I paid for the same set of fixes.*

![Scatter of RoadmapBench mean weighted reward against estimated cost per run for each setup.](benchmark/charts/c4_scatter_rb.png)

*Figure 16. RoadmapBench, mean weighted reward against estimated cost per run. Each dot averages 19 jobs, and the vertical axis gives credit for getting part of a job right.*

![Chart of SWE-Bench Pro tasks gained or lost against plain versus total estimated cost relative to plain.](benchmark/charts/c4_tradeoff_swe.png)

*Figure 17. SWE-Bench Pro, tasks gained or lost against plain versus cost relative to plain. The two setups that matched plain on fixes both more than doubled the estimated bill.*

![Chart of RoadmapBench full solves gained or lost against plain versus total estimated cost relative to plain.](benchmark/charts/c4_tradeoff_rb.png)

*Figure 18. RoadmapBench, the same trade-off on 19 jobs. The v4j dot sits four jobs below plain. It picked up Diesel and missed five that plain finished.*

### Time

Mean wall time per SWE-Bench Pro issue was 14.6 minutes for plain, 24.6 with parallel helpers and 55.9 for gstack. On RoadmapBench plain's median job took 16.8 minutes and its mean was 36.3. A few long afternoons do that. gstack's median RoadmapBench run hit the 120-minute cap.

![Mean and median wall time per SWE-Bench Pro run for each setup.](benchmark/charts/c4_time_swe.png)

*Figure 19. SWE-Bench Pro, minutes per run, mean and median, 47 runs each. Measured on a shared PC with load spikes, so compare within this round only.*

![Mean and median wall time per RoadmapBench run for each setup.](benchmark/charts/c4_time_rb.png)

*Figure 20. RoadmapBench, minutes per run, mean and median, 19 runs each. For plain the middle job took about 17 minutes and the average was over 36.*

### The helper experiment I nearly left out

In the plain runs I never saw Claude recruit helpers. So I asked it to. That took the average issue from 14.6 minutes to 24.6 and the estimated cost from $1.02 to $3.99, for 45 fixes instead of 46. On RoadmapBench the average run went from $4.58 to $12.11, for 15 full solves instead of 16. I could easily imagine a different single agent having a bad afternoon and losing one. I'd be surprised to get all that extra reading for free.

### Where the extra went (exploratory)

A heuristic classifier put every tool call and model request into a phase. The labels are guesses. I rebuilt the table on the counted attempts: 525 of 528 runs are covered, and three RoadmapBench reruns (prm-5.0.0 pstack and v4g-opus, opt-2.0.0 gstack) aren't, because their overhead rows were built before the reruns ([`benchmark/derived/overhead_summary.csv`](benchmark/derived/overhead_summary.csv)).

| | plain | plain-parallel | pstack | gstack | v4g | v4g-opus | v4j | v4k |
|---|---|---|---|---|---|---|---|---|
| Lead waiting on helpers, % of wall (SWE / RB) | 0 / 0 | 53.1 / 30.3 | 39.5 / 31.8 | 14.7 / 19.6 | 6.6 / 9.9 | 9.3 / 2.2 | 45.7 / 52.8 | 83.0 / 93.5 |
| Planning, % of agent time | 0.0 / 0.0 | 0.0 / 0.0 | 0.3 / 0.1 | 16.6 / 21.8 | 0.8 / 0.6 | 1.4 / 1.2 | 0.6 / 0.9 | 0.0 / 0.0 |
| Reading the pack's own playbooks, % of agent time | 0.2 / 0.2 | 0.4 / 0.3 | 4.7 / 2.2 | 9.7 / 9.6 | 4.5 / 5.5 | 9.7 / 3.5 | 11.3 / 7.7 | 9.9 / 5.6 |
| Extra reads of files another agent had read, per run | 0 / 0 | 14.2 / 31.3 | 7.3 / 12.4 | 40.2 / 105.9 | 2.1 / 3.4 | 8.3 / 8.3 | 4.5 / 8.2 | 1.4 / 4.5 |
| Runs covered (SWE / RB) | 47 / 19 | 47 / 19 | 47 / 18 | 47 / 18 | 47 / 19 | 47 / 18 | 47 / 19 | 47 / 19 |

v4k's manager spent 93.5% of the elapsed time on the bigger jobs waiting for its Opus developer (median run 92.6%). It forwards the job and waits, which is what I built it to do. In effect v4k is one Opus developer with a Haiku receptionist. I think I'd got the hang of this executive thing.

The duplicate-read row needs care. On RoadmapBench about 24 files per run were read by more than one agent with parallel helpers, and about 40 with gstack. Counting every extra read of those files gives the 31 and 106 in the table. Some of that is exactly what you'd want. I'd be annoyed if a reviewer took the author's word for what was in a file. I can tell you two agents opened the same file. I can't tell you the second one was wasting my money.

### The round's total

- The 528 counted main-round runs come to an estimated **$2,336** at list prices (about $2,375 with cache writes priced by lifetime). The 17 set-aside first tries add about $282.
- The 612 follow-up rows add about **$1,362**.
- Real money is a different question. Most runs were on a Claude Ultra subscription ($200 a month). The 17 SWE-Bench Pro rows that billed the organisation API key list at $59. The cloud VM was billed separately and isn't in any figure here. If my mum's reading this, the $2,336 is what it would've cost on the meter.
- Summed wall time is 281 hours for the main round, 289 for the follow-up and 122 for the four-hour round. Runs overlapped, so that isn't calendar time. Cumulative agent time, lead plus helpers, was 1.16 times wall time in the main round, from 0.98x to 2.31x by setup.

---

## 9. Close enough doesn't count

![A proud robot presents a red convertible while one wheel still lies on the floor.](assets/images/09.png)

**Question: how much finished work hides inside a partial score?**

RoadmapBench gives partial credit, so a setup can average decently while finishing few jobs. I split each submission by reward. The 0.75 cut is mine, chosen after seeing the data.

| Setup | Full (1.0) | Near miss (0.75 to <1) | Partial (>0 to <0.75) | Zero |
|---|---|---|---|---|
| Plain Claude Code | 16 | 1 | 0 | 2 |
| Plain + parallel agents | 15 | 1 | 1 | 2 |
| pstack | 14 | 2 | 1 | 2 |
| gstack | 11 | 2 | 3 | 3 |
| HippoStack v4g | 10 | 1 | 7 | 1 |
| HippoStack v4g-opus | 14 | 1 | 2 | 2 |
| HippoStack v4j | 12 | 1 | 4 | 2 |
| HippoStack v4k | 15 | 2 | 0 | 2 |

Plain's near miss is mko-3.0.0 at the 0.875 ceiling, and its two zeros are Diesel and Polars. My hands-off manager (v4k) looks like plain: finish or fail. v4g left seven jobs somewhere in the middle. On glz-3.0.0, for example, v4g and v4j each scored 0.167 while all six Opus-coded setups scored 1.

A score of 0.75 doesn't mean three quarters of the engineering is done. One test can cover far more work than another. If I need a patch that passes everything before I can go home, I count full solves. If I'm deciding what to pick up tomorrow, I'd like to know which bit is missing. I didn't sit down and finish these patches, so I don't have a figure for the hours they'd save.

![Stacked bars of RoadmapBench submissions per setup split into full passes, near misses, lower partial scores and zeros.](benchmark/charts/c9_outcomes_rb.png)

*Figure 21. RoadmapBench, 19 submissions per setup, by outcome band. The 0.75 cut is mine and post hoc. A score of 0.75 doesn't mean three quarters of the work is done.*

---

## 10. Nobody was calling upstairs

![A hippo manager waits beside a red telephone long enough for cobwebs to form.](assets/images/10.png)

**Question: did the cheap manager escalate when it should have, and would an outside rule have done better?**

### Inside HippoStack

My business plan was simple. Let Haiku do the work, and when it gets stuck, pay Opus to have a go. Across all 66 v4g runs, Haiku called Opus zero times. No `claude-opus` request appears in any v4g run's token log.

In v4j I'd told Haiku to hand the coding to a Sonnet developer. On 15 of the 47 SWE-Bench Pro issues it wrote the code itself. A 16th went to the Opus developer the rules allow for risky jobs. That's how I ended up writing a hook to take away Haiku's permission to edit files.

### The hooks

![A hippo security guard sleeps at the desk while a robot walks through a broken turnstile.](assets/images/12.png)

HippoStack's hooks open a job folder when a session starts and refuse to let it finish without proof files and a report. In v4k one more hook keeps the lead out of the code while a job is open. Each hook had 10 seconds. If it didn't come back in time, Claude Code carried on, the other checks found no open job, and nothing was enforced.

| Setup | Start hook opened no job, SWE (of 47) | Same, RB (of 19) | of which a timeout was recorded, RB |
|---|---|---|---|
| v4g | 11 | 5 | 3 |
| v4g-opus | 11 | 5 | 3 |
| v4j | 25 | 5 | 3 |
| v4k | 17 | 8 | 6 |

Every SWE-Bench Pro case has a recorded timeout. On RoadmapBench two jobs (fal-1.3.0 and pyg-1.6.3) opened no job in all four versions and left no timeout record, so I don't know why. On 17 of v4k's 47 issues the guard never got its turn. Haiku still coded only twice, both on Navidrome. If I'd looked only at who wrote the code, I'd have thought the guard was having a terrific week.

gstack's guard on destructive commands has the same 10-second limit. It timed out 461 times across 49 of gstack's 66 runs (203 times in 32 SWE-Bench Pro runs, 258 in 17 RoadmapBench runs). I didn't find evidence that anything destructive got through. I spent a lot of time reading the instructions I'd given these agents. I should've spent more checking which instructions ever got their turn.

### A rule from outside (simulation, exploratory)

I had both models' results already, so I could play out what would have happened if I'd started cheap and sent a job to plain Opus whenever a signal fired. The recorded plain run stands in for the retry, starting from scratch, and time is serial. The signals were a timeout and a regex for the agent admitting gaps in its final report ([`benchmark/data/routing.json`](benchmark/data/routing.json), [`benchmark/derived/audit_stats.md`](benchmark/derived/audit_stats.md) section 8).

| Case (cheap arm v4g) | Rule | Caught failures | Needless sends | Missed failures | Solved | Est. total $ | Min per task |
|---|---|---|---|---|---|---|---|
| SWE-Bench Pro | plain alone | – | – | – | 46 / 47 | 48.16 | 14.6 |
| | timeout or admits gaps | 0 | 4 | 6 | 41 / 47 | 51.42 | 19.8 |
| | knows after paying for the first attempt | 6 | 0 | 0 | 46 / 47 | 52.45 | 17.1 |
| | knows before starting | – | – | – | 46 / 47 | 46.11 | 15.8 |
| RoadmapBench | plain alone | – | – | – | 16 / 19 | 87.02 | 36.3 |
| | timeout | 1 | 0 | 8 | 10 / 19 | 54.76 | 42.0 |
| | timeout or admits gaps | 2 | 1 | 7 | 11 / 19 | 63.18 | 44.3 |
| | knows after paying for the first attempt | 9 | 0 | 0 | 17 / 19 | 92.18 | 51.9 |
| | knows before starting | – | – | – | 17 / 19 | 68.46 | 31.2 |

On the 47 issues the realistic rule sent four jobs upstairs. Haiku had already solved all four. It missed all six I actually needed help with. On RoadmapBench the timeout caught one failure, and it was Polars, which nobody can pass, so plain's retry scored 0 too. Adding the agent's own reservations caught one more (dsl-2.2.0), sent one good solution upstairs (pyg-1.6.3) and left seven misses alone. That got me 11 finished jobs. Unplugging the phone gets 10.

Then I cheated. Even with an oracle that sees the hidden test results before deciding, starting cheap cost about 6% more ($92.18 against $87.02) and took 43% longer (51.9 against 36.3 minutes per task) than going straight to plain, for one extra job. Guess which job. Diesel, which v4g solved on its own and plain didn't. With v4j as the cheap arm the after-the-fact oracle comes out about 1% cheaper than plain, so the 6% is specific to v4g.

I'd lumped two quite different superpowers together. Knowing who to give a job to before anyone starts lets you skip a bad first attempt. That oracle would have finished 17 for $68.46, about 21% less than plain, and a bit less waiting. Knowing that a cheap attempt has failed means you've already sat through it. Nobody gave me the first crystal ball, and the realistic signals gave me neither.

What I didn't test:

- a second agent that gets the working directory, tries the feature and decides
- Opus picking up where Haiku left off instead of starting over
- escalating on build or visible-test failures
- a same-model retry
- v4k as the cheap arm

![Confusion matrices showing when a timeout or an admission of gaps would have triggered a second attempt, against which cheap attempts actually failed.](benchmark/charts/c10_confusion.png)

*Figure 22. How well the warning signals caught v4g's failures on both benchmarks. Recorded runs, simulated routing, exploratory.*

![Bar chart comparing solves, estimated cost and time for five ways of deciding whether to start another attempt on RoadmapBench.](benchmark/charts/c10_routing_rb.png)

*Figure 23. RoadmapBench, five routing rules on recorded runs. Starting cheap and retrying every failure took the estimated total from $87.02 to $92.18 and the average wait from 36.3 to 51.9 minutes. The first attempt is already on the bill by the time you know to try again. The before-starting oracle isn't drawn here (see the table).*

---

## 11. What happens when we hire cheaper employees?

**Question: does a pack lift a smaller model toward its own plain baseline?**

If Opus could solve 46 of 47 issues alone, I'd given management one chance to be useful. Haiku 5.5 and Sonnet 5.6 might appreciate a bit more supervision. So I ran plain, HippoStack (the v4g files), pstack's Claude Code build and gstack again, with every role and the session pinned to one small model. Each pack is compared with plain on the same model. These arms were preregistered on Dec 22, before any of them ran. The rescue, loss and interaction analyses in Chapter 12 were not.

Two runs broke the pin. In two pstack-cc-haiku runs a pstack worker's requests were served by an Opus model (`claude-opus-5`): 58 requests on element-web-ecfd1736 (the Haiku session copied a full model name from pstack's skill text) and 18 on navidrome-874b17b8 (it passed `model: "opus"` to a subagent). Every alias and `CLAUDE_CODE_SUBAGENT_MODEL` were pinned. I scanned every small-model row on both machines for any other model and found none. The primary view leaves the two runs out, which is why pstack-cc-haiku has 45 SWE-Bench Pro tasks. The element-web run was that arm's only SWE-Bench Pro solve that plain Haiku missed.

### SWE-Bench Pro, 47 tasks

| Model | Setup | Solved | Rate (95% Wilson) | Est. $/solve | Mean min |
|---|---|---|---|---|---|
| Haiku 5.5 | Plain Claude Code | 42/47 | 89% (77–95) | $0.13 | 10.6 |
| Haiku 5.5 | HippoStack | 42/47 | 89% (77–95) | $0.34 | 14.2 |
| Haiku 5.5 | pstack-cc | 39/45 | 87% (74–94) | $0.17 | 16.0 |
| Haiku 5.5 | gstack | 41/47 | 87% (75–94) | $0.57 | 23.4 |
| Sonnet 5.6 | Plain Claude Code | 46/47 | 98% (89–100) | $0.48 | 11.1 |
| Sonnet 5.6 | HippoStack | 45/47 | 96% (86–99) | $1.09 | 14.9 |
| Sonnet 5.6 | pstack-cc | 43/47 | 91% (80–97) | $1.47 | 21.9 |
| Sonnet 5.6 | gstack | 40/47 | 85% (72–93) | $7.12 | 51.4 |

### RoadmapBench, 19 tasks

| Model | Setup | Mean reward (primary) | Full solves | Est. $/solve | Wilcoxon p vs same-model plain (Holm over 6) |
|---|---|---|---|---|---|
| Haiku 5.5 | Plain Claude Code | 0.808 | 9 | $2.30 | – |
| Haiku 5.5 | HippoStack | 0.726 | 9 | $2.53 | 0.234 (0.703) |
| Haiku 5.5 | pstack-cc | 0.715 | 8 | $2.85 | 0.125 (0.500) |
| Haiku 5.5 | gstack | 0.442 | 4 | $17.56 | **0.0019 (0.011)** |
| Sonnet 5.6 | Plain Claude Code | 0.894 | 14 | $2.88 | – |
| Sonnet 5.6 | HippoStack | 0.859 | 15 | $3.11 | 0.875 (1.000) |
| Sonnet 5.6 | pstack-cc | 0.834 | 13 | $8.34 | 0.500 (1.000) |
| Sonnet 5.6 | gstack | 0.719 | 7 | $37.37 | **0.0020 (0.011)** |

Sources: [`benchmark/data/summary_small.json`](benchmark/data/summary_small.json), [`benchmark/derived/audit_stats.md`](benchmark/derived/audit_stats.md) section 4.

What I take from these:

- **No pack beat its own plain on either primary measure.** On SWE-Bench Pro no pack solved more than same-model plain. On RoadmapBench every pack had a lower mean reward than same-model plain.
- **gstack was clearly worse on RoadmapBench.** On mean reward, with the same Wilcoxon test as the main round, gstack on Haiku and on Sonnet both stay below 0.05 after Holm (0.011). An earlier draft said every Holm-corrected value here was 0.094 or more. That was true only for the McNemar test on full solves.
- **My one bright spot is a single job.** HippoStack on Sonnet finished 15 bigger jobs to plain's 14. Its mean reward was lower (0.859 against 0.894), and mean reward was the measure I'd written down in advance. I nearly wrote a flattering paragraph about it. Then I remembered which measure I'd picked.
- **Every pack cost more than plain on the same model,** from 1.10x (HippoStack and pstack-cc on Haiku, RoadmapBench) to 12.99x (gstack on Sonnet, SWE-Bench Pro), estimated over paired tasks.
- **Plain Sonnet came close to plain Opus.** Both solved 46 of 47 issues, and plain Sonnet averaged 0.894 on RoadmapBench against Opus's 0.888 with 14 full solves to 16. Its estimated cost per solve was $0.48 against $1.05, and $2.88 against $5.44. These are separate arms on partly different machines and dates, with no paired test.

The paired counts per pack are in [`benchmark/derived/capability_tables.md`](benchmark/derived/capability_tables.md). With its two pin-violation runs included, pstack-cc-haiku solves 40 of 47 against plain Haiku's 42 (1 rescued, 3 lost). The conclusion doesn't change.

---

## 12. Does orchestration matter less as models get better?

![A tiny robot with a magnifying glass checks which way envelopes travel on a conveyor belt.](assets/images/11.png)

**Question: do the packs help a weaker model more than a stronger one?**

Everything in this chapter is exploratory. I defined the rescue and loss counts, the interaction and the size splits on Dec 26, after partial results were in. The comparison I'd fixed in advance was each pack against plain on the same model.

### What's compared

- Only the three packs that ran at all three model sizes go into the pools: HippoStack (v4g files, `tstack-haiku`, `tstack-sonnet`, `tstack-v4g-opus`), pstack's Claude Code build and gstack.
- Plain + parallel agents and the Cursor-tree pstack ran on Opus only and stay out. So do the mixed-model HippoStack versions (v4g, v4j, v4k), which have no same-model plain.
- On Opus, plain, gstack and v4g-opus ran on the PC (Dec 21 to 23) and pstack-cc on the VM (Dec 26 to 27). One of the three Opus comparisons crosses machines and dates. Every Haiku and Sonnet pair shares a machine, task by task. Every arm in this chapter ran at effort high.
- A **rescue** is a task the pack fully solved and plain on the same model didn't. A **loss** is the reverse. Plain's misses are the ceiling for rescues.

### Results

| Benchmark | Model | Pack–task pairs (unique tasks) | Plain missed: pairs (tasks) = rescue ceiling | Rescued pairs (tasks) | Plain solved: pairs (tasks) | Lost pairs (tasks) | Net |
|---|---|---|---|---|---|---|---|
| SWE-Bench Pro | Haiku 5.5 | 139 (47) | 14 (5) | 4 (3) | 125 (42) | 7 (5) | −3 |
| SWE-Bench Pro | Sonnet 5.6 | 141 (47) | 3 (1) | 0 (0) | 138 (46) | 10 (7) | −10 |
| SWE-Bench Pro | Opus 5.6 | 141 (47) | 3 (1) | 0 (0) | 138 (46) | 5 (4) | −5 |
| RoadmapBench | Haiku 5.5 | 57 (19) | 30 (10) | 3 (3) | 27 (9) | 9 (7) | −6 |
| RoadmapBench | Sonnet 5.6 | 57 (19) | 15 (5) | 4 (2) | 42 (14) | 11 (7) | −7 |
| RoadmapBench | Opus 5.6 | 57 (19) | 9 (3) | 0 (0) | 48 (16) | 10 (6) | −10 |

Sources: [`benchmark/data/capability_summary.json`](benchmark/data/capability_summary.json), [`benchmark/derived/capability_tables.md`](benchmark/derived/capability_tables.md).

Plain Haiku didn't fully solve 10 of the 19 bigger jobs, and 9 of those 10 still got partial credit. The three packs had 30 chances between them and took three, on three different jobs. On the nine jobs plain Haiku solved they had 27 chances to drop one, and dropped nine, on seven different jobs. Diesel was dropped by all three.

With Opus the packs had nine chances on RoadmapBench (three jobs times three packs) and took none. One of those three jobs was Diesel, where every Opus-written patch hits the gate line. On SWE-Bench Pro plain Opus had left them one issue. It's difficult to look like a brilliant manager when your staff already do nearly everything.

Pooled, losses outnumber rescues for every model on both benchmarks. Per pack that fails twice: HippoStack on Sonnet RoadmapBench (2 rescues, 1 loss) and HippoStack on Haiku SWE-Bench Pro (2 and 2). The regrade rule only ever regraded failures, so it can only have removed losses. On the official grades the pooled losses would be 10, 11 and 6 on SWE-Bench Pro and 11 for Opus on RoadmapBench.

![Bar chart of full solves for plain and the three packs on Haiku 5.5, Sonnet 5.6 and Opus 5.6, on both benchmarks.](benchmark/charts/c12_accuracy_by_model.png)

*Figure 24. Full solves for plain and the three packs on each model, with Wilson intervals. HippoStack here is one model throughout. The mixed-model versions are left out.*

![Chart of the percentage-point change in full solves for each pack against plain on the same model.](benchmark/charts/c12_delta_vs_plain.png)

*Figure 25. Change in full solves against same-model plain, per pack, with the pooled change and a task-cluster interval. The little positive mark for HippoStack on Sonnet is the difference one job makes out of 19.*

![Paired bars of rescues and losses for each model on each benchmark, pooled over the three packs, with the number of chances for each.](benchmark/charts/c12_rescue_break.png)

*Figure 26. Rescues (pack solved, plain on the same model missed) and losses (the reverse), pooled over three packs. A job can appear once for each pack, so the bars count pack–task pairs. Pooled, losses outnumber rescues for every model. Per pack they don't in two cells.*

![Scatter of estimated cost per solve against solve rate for every model and pack, cost on a log scale.](benchmark/charts/c12_cost_vs_correct.png)

*Figure 27. Estimated cost per solve against solve rate, every model and pack, log cost axis, list prices with cache writes at 1.5x. Same-model comparisons, before I let each pack choose its own staff.*

### Does the model change the effect?

For each benchmark I took the mean of "pack minus same-model plain" over matched tasks and packs, then compared Haiku and Sonnet with Opus. The interval resamples tasks, with every result for a task moving together (4,000 resamples).

| Benchmark | Measure | Haiku minus Opus (95%) | Sonnet minus Opus (95%) |
|---|---|---|---|
| SWE-Bench Pro (45 matched tasks) | full solves | +0.0 pts (−5.9 to +6.7) | −3.7 (−8.9 to +1.5) |
| RoadmapBench (19) | full solves | +7.0 (about −15 to +28) | +5.3 (−19.3 to +31.6) |
| RoadmapBench (19) | **mean reward, the preregistered measure** | **−11.4 (−24.4 to −1.3)** | −2.3 (−16.6 to +10.0) |

On full solves, adding a pack looked about seven points less painful for Haiku than for Opus on the bigger jobs. On mean reward, the measure I'd picked in advance, it went the other way: the packs cost Haiku about 11 points more than Opus, and that interval excludes zero. gstack drives it (−24.2, interval −41.1 to −8.7). So "orchestration helps weaker models more" isn't shown, and on RoadmapBench's own measure the evidence leans the opposite way. The lower end of the full-solve interval moves between about −14 and −16 with the random seed.

### Does task size change it?

I split each benchmark at the median reference patch size. Pooled over the three packs, here's the share of plain's successes the packs lost:

| Benchmark | Model | Smaller half | Larger half |
|---|---|---|---|
| SWE-Bench Pro | Haiku | 2/65 (3%) | 5/60 (8%) |
| SWE-Bench Pro | Sonnet | 6/72 (8%) | 4/66 (6%) |
| SWE-Bench Pro | Opus | 2/72 (3%) | 3/66 (5%) |
| RoadmapBench | Haiku | 4/18 (22%) | 5/9 (56%) |
| RoadmapBench | Sonnet | 5/24 (21%) | 6/18 (33%) |
| RoadmapBench | Opus | 7/30 (23%) | 3/18 (17%) |

The larger half lost more in four of six cells. Split by files changed instead of lines and you also get four of six, but in different cells: both Opus rows flip. On SWE-Bench Pro the two measures agree on which half a task belongs to for only 26 of 47 tasks. No Spearman correlation between a size measure and the per-task effect has an interval that excludes zero. With nine or ten bigger jobs on each side, I'd want a lot more examples before building a rule into trmi.

![Chart of the share of plain's successes lost with a pack, in the smaller and larger half of each benchmark by reference patch size.](benchmark/charts/c12_break_vs_size.png)

*Figure 28. Losses as a share of plain's successes, smaller against larger half by reference-patch lines. I only counted jobs plain solved in each half, so the samples get small fast.*

### What I found in the traces

I read all 11 pooled rescues and 31 of the 52 pooled losses. The 21 unread losses are 12 RoadmapBench and 9 SWE-Bench Pro cases, and I've only got grades for them. Here are the readings I trust. Everything else in the claim ledger is marked low confidence.

**Element Web, the backwards messages.** The task was to merge overlapping search results into one tile, so a word that appears in two nearby messages doesn't make you read the same stretch of conversation twice.

- Plain Haiku wrote the code, wrote a test, ran it and passed. The server sends the newest messages first. Haiku's test fed them oldest first, so the code and its test agreed beautifully and the merge never fired on the real order. Its final report even listed "if the server returns newest first, the overlap check would rarely match" as a decision to check. It didn't go and check.
- Haiku running gstack made the same mistake first. In gstack's scheduled `/review` turn the same Haiku session noticed the server's order, wrote a test that fed results the way the server sends them, watched it fail and fixed the code. There was no separate reviewer agent. This is a review step catching a real bug in one run. It isn't an independent reviewer, and one run doesn't show that review helps on average.
- HippoStack on Haiku passed too. I went looking for the clever bit of HippoStack that deserved the credit. Its first edit already reversed the newest-first list before merging.

**Diesel again.** Of the six small-model losses on dsl-2.1.0, the three Sonnet ones are the gate line from Chapter 6. The three Haiku ones are other compile failures. So half of that job's losses are the grading quirk and half are real defects.

**openlibrary-322d7a46 cuts both ways.** It supplies 6 of the 26 discordant SWE-Bench Pro pairs, and every failure is the same pair of delete and redirect checks. In tstack-sonnet the reviewer called a deletion "a regression", the session restored it, and the final grade failed exactly those checks. That's a strong candidate for a review-caused loss, unconfirmed by a regrade. This job's outcome hinges on one ambiguous spec choice, so I don't read its rescues or losses as pack effects.

**The rest** of the rescues look like first-pass differences: one setup happened to make the deciding choice before any review ran. In two of the nine rescue cases where plain's failure was visible, plain wrote its own tests and the tests shared its wrong assumption. If I paid for a second pair of eyes, I'd give them a fact to check against the outside world, like "find a real server response before you read the test."

Nothing here isolates a single component. No arm removes planning, review or delegation on its own, so I can't credit or blame any one of them.

---

## 13. Fine, I'll run them the way their authors meant

![A deadpan hippo with two round ears, in a cream suit, steps out of a brass lift to applause from six mouthless robots.](assets/images/13.png)

**Question: what happens when each tool runs the way its author ships it?**

The first two rounds put every setup on the same footing: same model, same effort, Claude only, nobody at the keyboard. That's fair for comparing workflows. It isn't how any of these tools is meant to run, and I'd made several of the decisions on Garry's and Lauren's behalf. So I ran one more round on the cloud VM, reported separately. It's exploratory. It changes no number in Chapters 4 to 12.

### What ran

| Setup | What it got | Effort | What the logs show |
|---|---|---|---|
| `plain-full` | the task, nothing else | Claude Code's default | medium in all 66 runs |
| `gstack-full` | `/office-hours {task}`, `/autoplan`, "Build it.", `/review`, `/qa`, `/gstack-ship`, with Codex 0.174.0 on my $20 ChatGPT plan | gstack's own | all six stages sent in 24 of 25 counted runs. Codex did more than its readiness check in 17 of 25 (13 of 16 SWE-Bench Pro, 4 of 9 RoadmapBench) |
| `pstack-cc-full` | `/pstack:poteto-mode {task}`, pstack's own model choices | pstack's own | developers spawned in 47 of 66 runs (31 of 47, 16 of 19). In the runs with developers, xhigh effort appears in 24 and only medium in 18. No review panel ran: every request in all 66 runs went to Opus 5.6 |
| `tstack-full` | `/tstack Use the full team. {task}` | HippoStack's own per role | Fable and Sonnet in all 66 runs, Opus as manager |

All four shared a 240-minute cap, the same scripted reply, the same tasks, images, hidden tests and grader, and the VM. Before any counted run I ran each setup once on one task and read the trace. Two things had to be fixed first. gstack's Codex couldn't start its own sandbox inside Docker, and gstack documents a switch for exactly that (`GSTACK_CODEX_NO_SANDBOX=1`). And my router had a bug: asking for the full team couldn't get you the full team. The fix is one rule in [`skills/hippostack/SKILL.md`](skills/hippostack/SKILL.md) (commit 86c2b43 in my private repo, applied on top of v4g for this round).

Once that was fixed, my CTO turned up for all 66 jobs. I'd finally got the company I'd been describing to people.

Where Codex didn't review, the traces I read show the session declining to send code to an outside service without my consent. gstack's own docs make Codex reviews on by default, and a fresh install behaves the same way, so I left it alone.

### Then I ran out of Claude

On the first night 196 attempts ended on "You've hit your weekly limit · resets 9am (UTC)" (154 SWE-Bench Pro, 42 RoadmapBench). Claude Code returns that like an ordinary answer, so my benchmark, which I'd spent quite a while teaching to tell good software from bad, graded them. I threw all 196 out, taught the harness to treat the line as an outage, and reran after the reset. Every plain, pstack and HippoStack task got its rerun.

gstack didn't, because Codex ran out too, three times: at 02:41 UTC, around 15:26 and at 20:35. When Codex is out gstack carries on without it, which isn't gstack as designed, so every gstack run that hit the limit is left out. 41 of the 55 gstack tasks hit by the weekly limit never got a valid run.

At 18:30 UTC I set a stopping rule ([`PREREG-56.md`](benchmark/docs/preregistration/PREREG-56.md)). By then 149 of the 223 results I ended up counting were in, including all 9 bigger-job gstack results I use below. The rule gave gstack one last Codex window: every missing RoadmapBench task, then SWE-Bench Pro tasks in the seeded order, four at a time, until 20:30 or the first limit hit. That window started 18 runs at 19:10. Codex ran out 85 minutes later. 6 SWE-Bench Pro runs finished cleanly and all 6 solved their task. 10 ended on the limit. 2 RoadmapBench runs (dsl-2.2.0 and slt-1.0.0) hit the limit partway, carried on without Codex to the cap and scored 1. The rule leaves them out too, so it went against gstack. I've shown them below anyway.

The rule has one asymmetry. prm-5.0.0 hit the 240-minute cap before gstack reached `/review`, so it didn't run as designed either. It counts because Codex never hit the limit there. Without it, gstack's RoadmapBench result is 5 against plain's 7 on 8 tasks.

### Would somebody please say "save"?

![The robot team waits with the finished work outside an empty executive office.](assets/images/14.png)

On the first full-team pass through the 19 bigger jobs, ten of my submissions contained no source change. Two were empty and eight held only HippoStack's own notes.

HippoStack's full team does its work on a separate Git branch, a private copy of the project where the team can make a mess without disturbing yours. I'd designed it to wait for my permission before bringing the changes back. All I had to do was type "save". My side of the conversation was one sentence: "Go with your recommendation. Don't push, deploy or open PRs."

According to the sessions, the work was sitting there on the other branch. I couldn't check, because the branches went with the containers. I changed the harness to grade what "save" would have brought back, and reran all 19 bigger jobs, so the failures didn't get a second go the passes didn't. The first pass solved 9 of 19 (mean reward 0.474). The rerun solved 14 (0.779). Of the nine that had landed work the first time, eight passed again and fbr-2.37.0 fell to 0.25. Of the ten empty ones, six passed. SWE-Bench Pro wasn't affected: every run there left its change in the folder.

That one's on me. A tool that waits for a word nobody types does nothing unattended.

### Results

**All four on the same tasks.** These are the tasks where all four have a valid run: 16 of 47 SWE-Bench Pro tasks and 9 of 19 RoadmapBench tasks.

| Benchmark | Tasks | | plain | gstack | pstack | HippoStack |
|---|---|---|---|---|---|---|
| SWE-Bench Pro | 16 | solved | 15 | 15 | 15 | 15 |
| | | Claude tokens vs plain | 1x | 45.4x | 2.8x | 13.9x |
| RoadmapBench | 9 | solved | 8 | 5 | 7 | 8 |
| | | mean reward | 0.967 | 0.858 | 0.954 | 0.909 |
| | | Claude tokens vs plain | 1x | 14.8x | 2.5x | 7.5x |

**Each setup against plain on every task where both have a valid run.**

| Benchmark | Setup | Tasks | Setup solved | Plain solved | Setup only / plain only | Mean reward diff (95% bootstrap) | Claude tokens vs plain | Est. $/solve, setup vs plain |
|---|---|---|---|---|---|---|---|---|
| SWE-Bench Pro | gstack | 16 | 15 | 15 | 0 / 0 | 0.000 | 45.4x | $11.94 vs $0.69 |
| SWE-Bench Pro | pstack | 47 | 46 | 45 | 1 / 0 | +0.021 (0.000 to +0.064) | 2.1x | $1.85 vs $0.80 |
| SWE-Bench Pro | HippoStack | 47 | 45 | 45 | 0 / 0 | 0.000 | 10.7x | $8.79 vs $0.80 |
| RoadmapBench | gstack | 9 | 5 | 8 | 0 / 3 | −0.109 (−0.216 to 0.000) | 14.8x | $39.01 vs $2.61 |
| RoadmapBench | pstack | 19 | 14 | 15 | 0 / 1 | +0.007 (−0.018 to +0.039) | 2.1x | $11.74 vs $4.16 |
| RoadmapBench | HippoStack | 19 | 14 | 15 | 1 / 2 | −0.080 (−0.205 to +0.018) | 4.9x | $24.10 vs $4.16 |

Sources: [`benchmark/data/runs_native.csv`](benchmark/data/runs_native.csv), [`benchmark/derived/native_tables.md`](benchmark/derived/native_tables.md), [`benchmark/derived/audit_stats.md`](benchmark/derived/audit_stats.md) section 7.

Token ratios need care, because each pair has its own plain baseline. On gstack's 16 SWE-Bench Pro tasks plain averaged 0.40M Claude tokens per run, against 0.55M on all 47. On gstack's 9 RoadmapBench tasks it was 2.07M against 4.47M. So HippoStack's "10.7x" on all 47 issues and gstack's "45.4x" on 16 aren't on the same footing. On the common 16, HippoStack used 13.9x. Codex tokens aren't in any ratio or dollar figure: gstack's Codex sessions added 7.7M tokens over its 25 runs (about 1.4% of its Claude tokens), unpriced.

gstack's RoadmapBench interval is the one that looked like it excluded zero in an earlier draft (−0.030 at the top). That bound came from one random seed. Three of the nine tasks differ, all against gstack, and a resample contains none of them 2.6% of the time, so the exact upper bound is 0.000. Exact McNemar on those three tasks gives p = 0.25. Counting the two cap runs that lost Codex partway, gstack is 7 against plain's 10 on 11 tasks (−0.089, −0.184 to 0.000). The whole RoadmapBench gap is partial credit on three jobs.

![Bar chart: tasks solved on the tasks where all four as-designed setups have a valid run, 16 SWE-Bench Pro and 9 RoadmapBench.](benchmark/charts/c13_native_solved.png)

*Figure 29. Four-hour round, tasks where all four setups have a valid run. All four solved 15 of 16 SWE-Bench Pro tasks. Plain and HippoStack solved 8 of 9 RoadmapBench tasks. gstack covers a subset because my Codex allowance ran out three times.*

![Dot chart of Claude tokens per run relative to plain for pstack, HippoStack and gstack on each benchmark, log scale, each on its own matched tasks.](benchmark/charts/c13_native_tokens.png)

*Figure 30. Four-hour round, Claude tokens per run against plain, each pack on the tasks it shares with plain (47, 47, 16 and 19, 19, 9). Codex tokens are not counted. Token ratios and dollar ratios differ, because cache reads are most of the tokens and the cheapest kind.*

What I take from it, with the usual one run per task:

- **Running them as designed didn't change the answer.** On the 16 smaller jobs all four could be compared on, every setup finished 15. I'd have had a hell of a time guessing which was which from the scores. On the full 47, Lauren's pstack got the only extra solve, 46 to plain's 45. HippoStack and plain finished exactly the same 45. On the bigger jobs pstack and HippoStack each finished 14 to plain's 15, and HippoStack picked up one job plain missed and dropped two.
- **The full pipelines cost a lot more for that.** On the same tasks, about 2.5x to 2.8x plain's Claude tokens for pstack, 7.5x to 13.9x for HippoStack and 14.8x to 45.4x for gstack. Median time on the 16 shared SWE-Bench Pro tasks was 8 minutes for plain, 10 for pstack, 29 for HippoStack and 47 for gstack, on a VM that was badly overloaded at times.
- **Each fix cost me about eleven times as much.** At API prices each completed fix on the 47 issues worked out to $0.80 for plain and $8.79 for my full team, counting what I spent on the two we both missed. I was rather hoping the expensive version of my idea would give me a reason to keep paying for it.
- **gstack as designed doesn't fit a $20 Codex plan.** It ran out three times in a day. Having Codex access and getting a Codex review were two different things in 8 of 25 runs. I can't tell you how much time Garry's interview would save someone sitting there answering it. You've seen my contribution to the conversation.
- **Don't rank these tools from this round.** gstack's numbers rest on 16 and 9 tasks chosen by a quota and a rule I set after most results were in.

---

## 14. Would I still use HippoStack?

**Question: is any version of my pack worth using, on this evidence?**

On these two benchmarks, no HippoStack version did better than plain Claude Code.

| Version | SWE-Bench Pro solved (plain 46) | RB mean reward (plain 0.888) | Est. cost vs plain (SWE / RB) | Clean test? |
|---|---|---|---|---|
| v4g (Haiku codes, Fable reviews) | 41 | 0.778 | 0.97x / 0.52x | RB yes. SWE partly tuned on (3 of 47) |
| v4g-opus (same files, Opus) | 46 | 0.853 | 2.17x / 1.32x | RB yes |
| v4j (Haiku hands code to Sonnet) | 41 | 0.773 | 0.97x / 0.58x | RB yes, SWE tuned on |
| v4k (Haiku forwards to one Opus developer) | 45 | 0.876 | 1.51x / 1.74x | RB mostly, SWE tuned on |
| v4g files on Haiku 5.5 (vs plain Haiku) | 42 (42) | 0.726 (0.808) | 2.69x / 1.10x | RB yes |
| v4g files on Sonnet 5.6 (vs plain Sonnet) | 45 (46) | 0.859 (0.894) | 2.24x / 1.16x | RB yes |
| full team, as designed (Chapter 13) | 45 of 47 (plain 45) | 14 of 19 full (plain 15) | 10.7x / 4.9x tokens | exploratory |

Three things cut against what I hoped:

1. The version closest to plain is v4k, whose manager does nothing but forward my words to Opus.
2. v4g lost two of its own three tuning issues again.
3. The company in my design doc didn't turn up until I asked for it by name, and then it cost about eleven times plain per fix for the same fixes.

And one thing in its favour, held loosely: on RoadmapBench v4j and v4g cost the least per full solve, and they're the setups my pack was built to be. The intervals overlap plain's, the figure counts Diesel, and a cheap manager is only a bargain if you can live with its failures.

So here's what I'm doing with it. For a well-specified bug like the ones here, I'll start with plain Claude Code. I'm keeping the project notebook, because every job here started with an empty one and I learnt precisely nothing about whether it saves Zin and me from explaining the same thing next Tuesday. I'm keeping the bit where I can ask for proof that somebody actually tried the feature. And if I pay for another pair of eyes, I'll give them one particular assumption to check.

---

## 15. What I actually learned

1. **A strong single agent is a hard baseline.** Plain Opus 5.6 tied for the most solves on SWE-Bench Pro and had the highest primary score on RoadmapBench. Plain Sonnet 5.6 matched it on SWE-Bench Pro.
2. **More process bought more cost and time.** gstack and plain-parallel ran the most process and had the highest cost ratios (9.32x and 3.89x on SWE-Bench Pro, 4.89x and 2.64x on RoadmapBench), with no accuracy gain.
3. **Written rules were followed unevenly, and less by cheaper models.** The same v4g files produced a test-title lister in 46 of 47 runs on Opus and 7 of 47 on Haiku. v4j's "the lead doesn't code" rule was ignored in 15 of 47 SWE-Bench Pro runs.
4. **Enforcement by hooks is only as good as the hooks.** 10-second hooks timed out under load and failed open, in HippoStack and in gstack.
5. **My pack's one win came from leaving a line alone.** With that line undone, or the test call made explicit, every Opus-written patch passes too.
6. **Check the examiner before you trust the exam.** Four tasks had grading problems serious enough to decide results, and plain Opus's every main-round miss fell on one of them. My own gold check missed the Polars one.
7. **Self-reported doubt is a poor escalation signal.** On SWE-Bench Pro every "admits gaps" escalation was for finished work.
8. **Delegation's cost is mostly waiting and re-reading.** The hand-off messages themselves are small. That comes from a heuristic classifier and I'd treat it as a lead.
9. **Changes made after seeing results cost independence.** v4j and v4k's SWE-Bench Pro results are in-sample. RoadmapBench is the fair test for them.
10. **The packs didn't lift smaller models either.** Every pack cost more than plain on the same model, and gstack was clearly worse on RoadmapBench on Haiku and Sonnet.
11. **Regrade your failures, and say you only regraded failures.** Two agreeing regrades turned 11 failed or partial grades into passes, and all 11 helped a setup other than plain.
12. **Write down what "finished" means for a tool that waits.** HippoStack's full team scored zero on ten jobs because nobody said "save".

---

## 16. What I want to test next

![A hippo and a robot stare at an open dropdown menu on an old desktop computer.](assets/images/15.png)

These are plans, not results.

- **Three runs per task per setup,** as my original design said. That's the cheapest way to tell skill from luck.
- **Network off,** using each benchmark's offline protocol, plus a leak scan that understands RoadmapBench's task names.
- **A cleaned task set, fixed before any rerun.** Repair or drop Polars, regrade Open Library against a real database, and flag mko-3.0.0's ceiling. Make the grader print the path of every module it imports.
- **Regrade the passes too,** under the same two-agreeing-regrades rule, and the three Sonnet failures that missed the list.
- **Fresh tasks after the models' training cutoffs,** including UI work, where gstack's `/qa` browser and HippoStack's tester would have something to do.
- **The blind diff review I planned and didn't do.** Somebody reads every patch without knowing who wrote it and says which one they'd rather maintain in six months.
- **Escalation on independent checks.** A separate agent writes acceptance checks from the request before anyone codes, and the job goes upstairs on disagreement. Also: does Opus repairing Haiku's work cost less than Opus starting over?
- **gstack as its author runs it, on every task,** with a Codex plan that doesn't run out by lunchtime.

The one I most want to run is much smaller. Give one agent the dropdown bug and let it write the fix. Give a second agent the original request and the running app, leave out the first agent's explanation, and see what it tries. I'm particularly interested in where it clicks once the dropdown opens.

---

## 17. Limitations and fine print

The limits that matter most, in one place. Each chapter also states its own where it first matters, and [Known gaps](#known-gaps) lists what can't be checked.


- **One run per task and setup.** A one or two task difference is within noise. The Diesel repeats showed the same setup landing 0 of 5 and 4 of 5 depending on who held the pen.
- **Small samples.** 47 and 19 tasks. The 95% Wilson intervals on solve rates are 11 to 41 points wide.
- **Analysis chosen after the fact.** The McNemar, Wilcoxon and Holm framework, the routing simulation, the overhead breakdown, the rescue and loss counts and the four-hour round's stopping rule were all decided after results were seen. The preregistered rules are given beside them.
- **Tuned on the test.** v4g (3 issues), v4j and v4k were changed after seeing SWE-Bench Pro results.
- **Unequal models.** The mixed-model HippoStack versions differ from plain in model as well as workflow.
- **Network and contamination.** The network was open. RoadmapBench has no leak scan. The upstream fixes probably predate the models' training.
- **Shared, overloaded machines.** Up to 6 runs at once on the PC and about 30 on the VM at its worst, with disk stalls. Wall times compare only within a round. Load can push a grader into a timeout, which is why failures were regraded.
- **Machine confounds.** pstack-cc ran on the VM while plain and the other main setups ran on the PC. Small-model tasks were split between machines by task.
- **Costs are estimates.** Real spend is a subscription fee, a little API billing and a VM I didn't put in the data.
- **What these benchmarks can't measure:** interactive use and answering questions, project memory, UI or browser testing, code quality beyond hidden tests, shipping, multi-session work, and how a tool feels to use.
- **Diagnostic checks aren't scores.** The Diesel, Polars, Open Library and mko investigations explain grades. They don't change them.
- **Conflict of interest.** I built HippoStack. Claude helped design HippoStack, this experiment and this report.

---

## Appendix A. Inclusion sensitivity

**What each count is.** None of these is a count of independent jobs, and they shouldn't be added up.

| Set | Rows | What's in it | What's outside it, accounted for separately |
|---|---|---|---|
| Main round, counted | 528 | 8 setups × (47 + 19) tasks, one row each, PC | 17 capped first tries that were rerun (3 SWE, 14 RB), 3 SWE-Bench Pro infrastructure rows ("Credit balance is too low"), and about 30 starts killed by scheduler restarts that left no row |
| Follow-up, graded | 612 | 8 small-model setups × 66, pstack-cc × 66, plus 18 rows from two Cursor-tree pstack arms stopped after 9 SWE-Bench Pro tasks. PC 130, VM 482 | 2 small-model capped first tries, 11 overload set-asides. The primary view also drops the 2 pin-violation runs, leaving 610 |
| Four-hour round, counted | 223 | 3 setups × 66, plus gstack on 16 + 9 tasks. VM only | 196 weekly-limit attempts, 19 first-pass HippoStack RoadmapBench runs, 5 gstack runs moved to the Codex lane, 10 runs that ended on the Codex limit, 2 runs that hit it partway, 12 gstack runs stopped in flight, 2 crashes requeued, validation runs |
| Diagnostic | 15 runs | dsl-2.1.0 repeats on the PC | The Diesel checks A and B are regrades, not runs |

**Main round under other inclusion rules.** Solved tasks, plus mean reward for RoadmapBench.

| Setup | SWE primary | SWE official grades | SWE with capped first tries | RB primary | RB official | RB with capped first tries | RB without any rerun task |
|---|---|---|---|---|---|---|---|
| plain | 46/47 | 46/47 | 46/47 | 16, 0.888 | 16, 0.888 | 16, 0.888 | 14/17, 0.875 |
| plain-parallel | 45/47 | 44/47 | 45/47 | 15, 0.851 | 14, 0.842 | 15, 0.851 | 15/19, 0.851 |
| pstack | 46/47 | 46/47 | 46/47 | 14, 0.861 | 14, 0.861 | 13, 0.808 | 12/17, 0.844 |
| gstack | 43/47 | 42/47 | 43/47 | 11, 0.763 | 10, 0.759 | 8, 0.752 | 7/12, 0.823 |
| v4g | 41/47 | 41/47 | 41/47 | 10, 0.778 | 10, 0.778 | 10, 0.778 | 10/19, 0.778 |
| v4g-opus | 46/47 | 46/47 | 46/47 | 14, 0.853 | 14, 0.853 | 14, 0.853 | 12/16, 0.887 |
| v4j | 41/47 | 40/47 | 41/47 | 12, 0.773 | 12, 0.773 | 12, 0.773 | 12/19, 0.773 |
| v4k | 45/47 | 43/47 | 45/47 | 15, 0.876 | 15, 0.876 | 15, 0.876 | 15/19, 0.876 |

The rerun choice matters most for gstack (8 to 11 full solves on RoadmapBench). The grade correction matters for plain-parallel, gstack, v4j and v4k. Neither changes the order at the top.

**Follow-up under other inclusion rules** (SWE-Bench Pro solved).

| Setup | Primary | With pin violations | Official grades | Capped first try | Overload set-asides instead of reruns |
|---|---|---|---|---|---|
| plain-haiku | 42/47 | 42/47 | 42/47 | 42/47 | 42/47 |
| tstack-haiku | 42/47 | 42/47 | 40/47 | 42/47 | 41/47 |
| pstack-cc-haiku | 39/45 | 40/47 | 38/45 | 39/45 | 39/45 |
| gstack-haiku | 41/47 | 41/47 | 41/47 | 41/47 | 41/47 |
| plain-sonnet | 46/47 | 46/47 | 46/47 | 46/47 | 45/47 |
| tstack-sonnet | 45/47 | 45/47 | 44/47 | 45/47 | 44/47 |
| pstack-cc-sonnet | 43/47 | 43/47 | 43/47 | 43/47 | 43/47 |
| gstack-sonnet | 40/47 | 40/47 | 40/47 | 39/47 | 39/47 |

RoadmapBench small-model results don't move under these rules, except gstack-haiku's mean reward (0.442, or 0.435 with the set-aside runs).

**Four-hour round under other inclusion rules.**

| Variant | SWE: plain / gstack / pstack / HippoStack | RB: plain / gstack / pstack / HippoStack (solved, mean reward) |
|---|---|---|
| Primary (223 rows) | 45/47, 15/16, 46/47, 45/47 | 15/19 0.859 · 5/9 0.858 · 14/19 0.867 · 14/19 0.779 |
| Plus the 2 gstack runs that lost Codex partway | same | gstack 7/11, 0.884 |
| First-pass HippoStack RoadmapBench instead of the rerun | same | HippoStack 9/19, 0.474 |
| gstack first attempts instead of their Codex-lane reruns | gstack 14/16 | same |
| Without prm-5.0.0 (gstack capped before review) | same | gstack 5/8 against plain 7/8 |

---

## Appendix B. Statistics: planned and added later

**Planned (preregistered).**

- SWE-Bench Pro: resolve rate. HippoStack minus plain, pstack and gstack, paired bootstrap over tasks with 10,000 resamples, claim a difference only if the interval excludes 0. Gaps under about 15 points reported as no clear difference. Results in [`derived/audit_stats.md`](benchmark/derived/audit_stats.md) section 1. v4g and v4j against plain and against pstack exclude 0, at about 11 points.
- RoadmapBench: mean reward per setup, compared per task with plain. Differences under about 0.1 reported as no clear difference. No test was named. Results in section 2.
- v4g's three tuning issues reported apart from the other 44 (section 6).
- Small models: the setups, prompts, caps and graders, and the question "does a layer lift a smaller model toward plain Opus 5.6?". No statistic.
- Four-hour round: a paired comparison with plain on valid tasks, plus the stopping rule (set mid-round).

**Added later, and used in earlier drafts without saying so.**

| Change | Effect |
|---|---|
| Exact McNemar on full solves, two-sided, against plain | Adds p-values. On SWE-Bench Pro every difference is 0 or 1, so the Wilcoxon there equals the sign test and adds nothing |
| Wilcoxon signed-rank on reward, zeros dropped, scipy's exact method | gstack's main-round 0.031 holds under every tie and zero rule I tried (0.015 to 0.049) |
| Holm over the 7 comparisons with plain per benchmark and test (main), 8 or 6 small-model arms, 3 pstack comparisons | No main-round comparison clears 0.05 after Holm. gstack on Haiku and Sonnet RoadmapBench reward does (0.011) |
| Bootstrap with 4,000 resamples, seed 20261226, instead of the planned 10,000 | No conclusion changes at 10,000 (seed 20261228). One four-hour-round bound did depend on the seed and is now given exactly |
| Wilson intervals on solve rates, Newcombe paired intervals on solve-rate differences | Newcombe added Dec 28 because percentile bootstraps collapse to zero width when no task is discordant |
| Task-cluster bootstrap for pooled and interaction results | Results from one task move together, so three packs on one task aren't three pieces of evidence |
| The 0.75 near-miss band, the perfect picker, routing, overhead, rescues and losses, size splits, the pin-violation exclusion rule | All exploratory |

Seeds: run order LCG 20261217. Original bootstraps Python `random` 20261226. Audit bootstraps numpy 20261228.

---

## Appendix C. Cost method and rate card

**What's counted.** "Tokens" in every ratio means input + output + cache reads + cache writes, summed over the main session and every subagent, deduplicated by request. Cache reads are 92% to 97% of the input side, which is why token ratios and dollar ratios differ. Codex tokens are recorded in their own column and are in no ratio or dollar figure. Claude Code's own per-turn usage totals are cumulative across resumed turns, so summing them overcounts by up to eight times. I use the transcript counts.

**Rate card.** Anthropic list prices, per million tokens, read from the [pricing page](https://platform.claude.com/docs/en/about-claude/pricing) on 28 December 2026 at 04:15 UTC. Opus 5.6 and Sonnet 5.6 are listed at the same prices as Opus 5.5 and Sonnet 5.5.

| Model | Input | Output | Cache read | 5-minute cache write | 1-hour cache write |
|---|---|---|---|---|---|
| Opus 5.6 | $4 | $20 | $0.20 | $5 (1.25x) | $8 (2x) |
| Sonnet 5.6 | $2 | $10 | $0.10 | $2.50 | $4 |
| Fable 5.2 | $8 | $40 | $0.20 | 1.25x | 2x |
| Haiku 5.5, prompts up to 100K tokens | $0.10 | $0.50 | $0.01 | 1.25x | 2x |
| Haiku 5.5, prompts over 100K tokens (cache reads and writes count) | $0.50 | $2.50 | $0.05 | 1.25x | 2x |

**Choices.** Every headline dollar figure prices cache writes at 1.5x input, between the two lifetimes. The main round's transcripts record the split, and [`derived/cache_ttl_main.md`](benchmark/derived/cache_ttl_main.md) gives the main round re-priced by lifetime ($2,375 in total). Haiku is priced per request on its own card from per-request transcript counts ([`data/haiku_requests.csv`](benchmark/data/haiku_requests.csv), totals equal to each run's model totals in all 471 counted Haiku runs). Fable cache reads are priced at the listed $0.20. The phase-overhead classifier used an older flat cache-read rule, so only its shares are used, never its dollars.

**Not counted.** Subscription fees, the API key's actual invoices, PC electricity and the cloud VM. Cost per solve includes every counted failed run. The set-aside first tries are shown separately (Chapter 8).

---

## Appendix D. Data and reproduction

Everything a reader needs to check the numbers is under [`benchmark/`](benchmark/). Its [README](benchmark/README.md) has the data dictionary and file list.

**Free offline rebuild** (no network, no model calls, no Docker, about a minute):

```
pip install -r benchmark/requirements.txt
bash benchmark/rebuild.sh                 # charts, tables, NUMBERS.md from benchmark/data
python3 -I benchmark/analysis/audit_stats.py benchmark
python3 -I benchmark/checks/check_all.py  # duplicates, denominators, exclusions, rounding, costs, charts, links
```

On my machine the rebuild reproduces every published chart and chart CSV byte for byte. The run-level CSVs themselves are built from raw result rows that I haven't published (they hold agents' final messages). Rebuilding them from those rows gives byte-identical files.

**Paid reruns** need a Claude subscription or API key, the SWE-Bench Pro and RoadmapBench task images, Docker, and the harness in [`benchmark/harness/`](benchmark/harness/). Step-by-step instructions are in [`benchmark/REPRODUCE.md`](benchmark/REPRODUCE.md). The exact pack versions, prompts, models and effort for every setup are in [`benchmark/stacks/`](benchmark/stacks/README.md), and the Diesel experiment's scripts and logs in [`benchmark/diesel/`](benchmark/diesel/README.md). They cost real money and time, and results will differ run to run. Nothing in the checks or CI calls a model.

**Not published:** raw transcripts and result rows, hidden tests and reference solutions, task images, credentials, and my private trace notes.

---

## Appendix E. List of figures

Every figure appears once, inline, in the chapter named.

| # | File | Chapter | What it shows |
|---|---|---|---|
| 1 | `c2_how_plain` | 2 | Plain Claude Code's workflow, main round |
| 2 | `c2_how_gstack` | 2 | gstack as first run, four prompts |
| 3 | `c2_how_pstack` | 2 | pstack's lead and developers |
| 4 | `c2_how_hippostack` | 2 | HippoStack in the first round, chain unused |
| 5 | `c4_accuracy_swe` | 4 | SWE-Bench Pro solves, main round |
| 6 | `c4_accuracy_rb` | 4 | RoadmapBench reward and solves, main round |
| 7 | `c5_pairwise_swe` | 4 | SWE-Bench Pro pairwise wins |
| 8 | `c5_pairwise_rb` | 4 | RoadmapBench pairwise full solves |
| 9 | `c5_heatmap_swe` | 5 | The 13 SWE-Bench Pro issues somebody missed |
| 10 | `c5_heatmap_rb` | 5 | All 19 RoadmapBench jobs |
| 11 | `c5_coverage` | 5 | How many setups solved each task |
| 12 | `c6_dsl_counterfactuals` | 6 | Diesel, official and diagnostic grades |
| 13 | `c4_cost_per_solve_swe` | 8 | SWE-Bench Pro cost per solve |
| 14 | `c4_cost_per_solve_rb` | 8 | RoadmapBench cost per solve |
| 15 | `c4_scatter_swe` | 8 | SWE-Bench Pro solve rate against cost |
| 16 | `c4_scatter_rb` | 8 | RoadmapBench reward against cost |
| 17 | `c4_tradeoff_swe` | 8 | SWE-Bench Pro tasks gained against cost |
| 18 | `c4_tradeoff_rb` | 8 | RoadmapBench solves gained against cost |
| 19 | `c4_time_swe` | 8 | SWE-Bench Pro time per run |
| 20 | `c4_time_rb` | 8 | RoadmapBench time per run |
| 21 | `c9_outcomes_rb` | 9 | RoadmapBench outcome bands |
| 22 | `c10_confusion` | 10 | Routing signals against failures |
| 23 | `c10_routing_rb` | 10 | RoadmapBench routing rules |
| 24 | `c12_accuracy_by_model` | 12 | Solves by model and pack |
| 25 | `c12_delta_vs_plain` | 12 | Change against same-model plain |
| 26 | `c12_rescue_break` | 12 | Rescues and losses by model |
| 27 | `c12_cost_vs_correct` | 12 | Cost per solve against solve rate, all models |
| 28 | `c12_break_vs_size` | 12 | Losses by task size |
| 29 | `c13_native_solved` | 13 | As-designed round, common tasks |
| 30 | `c13_native_tokens` | 13 | As-designed round, tokens against plain |

Charts live in [`benchmark/charts/`](benchmark/charts/) as PNG and SVG, with the numbers each one shows in [`benchmark/charts/data/`](benchmark/charts/data/). Figures 1 to 4 describe the first round only. The illustrations in [`assets/images/`](assets/images/) are mine, made for this write-up. They carry no data.

---

## Appendix F. Claim ledger and errata

[`benchmark/CLAIM_LEDGER.md`](benchmark/CLAIM_LEDGER.md) lists every headline number with its scope, numerator, denominator, source file and field, computation, status and uncertainty.

Corrections against the Dec 27 draft, found in the Dec 28 audit:

- The statistics framework was labelled as calculated, without saying I chose it after the preregistration. The preregistered SWE-Bench Pro rule flags v4g and v4j as worse than plain.
- "Every failed or partial grade was regraded" is 197 of 200. The changed grades are now attributed by setup (6 of 11 to HippoStack). The Dec 26 load check that regraded 12 passes is now disclosed.
- Diesel's gate change first shipped in 2.1.1, not 2.2.0. The test edit is four rewritten calls, not "14 lines". The small-model patches are now checked: Sonnet moved the gate in 3 of 5, Haiku in 0 of 10.
- v4j's lead coded alone in 15 of 47 SWE-Bench Pro runs, not 16. RoadmapBench hook failures are 5, 5, 5 and 8 of 19, and not all of them were timeouts.
- The duplicate-read figures 31 and 106 are extra reads, not files (about 24 and 40 files per run).
- Cache writes are recorded by lifetime after all. A re-priced table is added and the 1.5x convention is disclosed.
- Chapter 11's "every Holm-corrected value is 0.094 or more" holds only for full solves. On reward, gstack on Haiku and Sonnet is clearly worse.
- The model interaction on RoadmapBench reverses sign on mean reward.
- The Element Web catch was gstack's scheduled review turn in the same session, not an independent reviewer.
- Break reading was partly done on Dec 26 and is now 31 of 52, not "not yet read". All 11 rescues are read.
- Four-hour round: gstack's RoadmapBench interval upper bound is 0.000, not −0.030. Token ratios are now given per task set. pstack's developers ran at xhigh in 24 of 47 runs, and its panels never ran. 41 of 55 gstack tasks hit by the weekly limit never got a valid run. The stopping rule came after 149 of 223 results.
- The published preregistration and deviations were partial copies. The complete files are now in [`benchmark/docs/preregistration/`](benchmark/docs/preregistration/).

---

## Appendix G. References and credits

- **gstack**, by [Garry Tan](https://x.com/garrytan), President and CEO of Y Combinator (as stated in gstack's README). <https://github.com/garrytan/gstack>, version 1.113.1.0 (commit ec10f546) in the main round. MIT licence.
- **pstack**, by Lauren Tan ([poteto](https://x.com/poteto)). pstack's README says its author has worked at Meta, Netflix and Cursor and is on the React core team. <https://github.com/cursor/plugins/tree/main/pstack>, version 0.15.51 (plugins commit 37a77f76). MIT licence.
- **SWE-Bench Pro**, by Scale AI. The public set and the V2 HARD-51 subset from `scaleapi/SWE-bench_Pro-os`. Paper: arXiv 2509.16941.
- **RoadmapBench**, by UniPat-AI. Its test files carry a canary asking that they not be published or trained on. This repository contains no hidden test, test name or reference solution. Where I describe one, it's a one-line summary.
- **Diesel**, by the Diesel maintainers. Commit [`721ec81e1`](https://github.com/diesel-rs/diesel/commit/721ec81e10981b3cc7076e2d73812b5c54bf4fa3) by aumetra, and releases [2.1.0](https://github.com/diesel-rs/diesel/releases/tag/v2.1.0), [2.1.1](https://github.com/diesel-rs/diesel/releases/tag/v2.1.1) and [2.2.0](https://github.com/diesel-rs/diesel/releases/tag/v2.2.0).
- **Claude Code** 2.1.354 and the Claude models, by Anthropic. Codex 0.174.0 by OpenAI.
- **The church executive** in the X article stays anonymous.
- Neither Garry Tan nor Lauren Tan reviewed or endorsed this report.

---

## Known gaps

Things I can't check from what survives, or haven't finished:

1. Three failed Sonnet grades (spc-3.1.0 pstack-cc-sonnet, ansible-de5858f4 gstack-sonnet, tutanota-f373ac38 gstack-sonnet) were never regraded under the rule. All three are non-plain.
2. Passing grades were regraded only on one task (12 of 12 held).
3. The Polars 51 of 51 and Open Library 8 of 8 results come from local reproductions whose run logs weren't kept.
4. 21 of the 52 pooled losses in Chapter 12 have grades but no trace reading.
5. Three of 528 main-round runs aren't in the overhead breakdown.
6. HippoStack's four-hour RoadmapBench "the work was on the branch" claim rests on what the sessions said. The branches went with the containers.
7. The full-team arm's home was v4g with the router fix applied. That home isn't in the archive, so I couldn't hash it.
8. No leak scan exists for RoadmapBench, and only a six-task sample was checked for network access to github.com.
9. The cache-lifetime re-pricing covers the main round only.
10. Nobody else has rerun any of this.

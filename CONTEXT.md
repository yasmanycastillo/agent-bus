# Agent Bus domain language

Agent Bus records and governs work performed by independent agents and runtimes.

## Architecture checkpoint · 2026-12-15

The operator approved [sections 1 and 2 through 2.7](docs/research/consolidacion/05-arquitectura.md) at the conceptual level. Objective, Task and Attempt identify the desired outcome, delegated responsibility and execution respectively. Operational memory belongs to the work. Continuity across agents, sessions, clients and runtimes is a design goal under evaluation. Guarantees depend on the evidence and control available for each action.

Under [decision 2.7](docs/research/consolidacion/10-urdivo.md), Urdivo may issue or hold decisions, verify results or convey a human decision within an explicit mandate. Agent Bus governs recognition for delegated work. Issuing, recognizing and applying a decision are separate acts. A sufficient decision need not be approved twice. Keep both products, repositories and stores independent.

**Experimental checkpoint completed** — The operator approved the [plan](docs/research/consolidacion/11-plan-experimental.md). [Report 12](docs/research/consolidacion/12-resultados-experimentales.md) and [individual traces](docs/research/consolidacion/12-evidencia.json) cover 37 conditions × 3 fresh runs, in order E1 → E2 → E4 → E3 on product baseline `bfa4a4d`. The scripts in [experiments/architecture](experiments/architecture/lab.py) are opt-in. The separate acceptance evaluator exits 1 on the recorded gaps.

- E1 recovered explicitly retained bytes, but losing the directory also lost the index. E2 rejected stale administrative actions while an old file descriptor could still write.
- E4 rejected replay against a later SHA. Repeating an approval for the same SHA created another review and audit record even within one session. Keyed handoffs behave differently across sessions.
- E3 duplicated an external effect after source restoration and explicit resubmission. Successful processes without Git HEAD also raised TypeError in `ExternalCommandRuntime.wait`, leaving attempts started.

**Resume here** — Review [the evidence and priorities](docs/research/consolidacion/12-resultados-experimentales.md#prioridades-para-la-revisión-del-operador) with the operator. Decide which contract or defect to investigate first. Do not begin product fixes, expand the experiments, integrate Urdivo or proceed to sections 3–6 without the next decision. [ADR-002 through ADR-005](docs/research/consolidacion/08-decisiones.md) remain proposed. The 36 selected ordinary tests passed before and after. Collection was unchanged at 1,556 tests. The full suite was not run.

## Language

The terms below describe existing workflows. In particular, the instruction coordinator and Git commit conventions are specific to those workflows. The approved architecture allows a broader coordination mandate and requires explicit evidence of which version was applied.

**Task plan**: A validated proposal of tasks and dependencies for one objective. It does not assign execution authority or prove that any task was completed.
_Avoid_: provider response, Hermes plan

**Capability**: A project-approved ability that makes an agent eligible for a class of tasks. A participant's self-description alone does not grant permission to claim work.
_Avoid_: model name, provider name

**Runtime attempt**: One identifiable execution of a task by a runtime. A retry is a new attempt linked to the same task.
_Avoid_: task, agent session

**Candidate commit**: The immutable Git commit submitted for tests and review.
_Avoid_: candidate branch, merge commit

**Integration commit**: The commit created on the target branch when an approved candidate is merged. Its identity normally differs from the candidate commit.
_Avoid_: reviewed SHA

**Artifact**: An immutable output of work, addressable by an Agent Bus identifier and bound to its producer and task.
_Avoid_: message attachment

**Evidence**: A claim about an acceptance criterion backed by a verifiable artifact, commit, or recorded review result.
_Avoid_: agent assertion

**Instruction**: A request the human has already confirmed, stored with `submit_instruction`. The agent that stores it is its coordinator; storing it does not start the work.
_Avoid_: prompt, plan

**Coordinator**: The agent that owns an instruction. Only it assigns that instruction's work and may close an implementation it assigned once the latest verdict on its latest candidate commit approves it. It does not do the assigned work itself.
_Avoid_: admin, orchestrator

**Assignment**: A part of an instruction given to one agent with `assign_work`, as an implementation or a review. A reviewer cannot implement the work it reviews. Self-assignments send no message.
_Avoid_: claim, handoff

**Review**: An assigned task that judges named implementations. It stays blocked until those implementations are submitted and closes once it approves every covered candidate commit.
_Avoid_: code review comment

**Verdict**: One reviewer's judgment (`approve` or `changes_requested`) on one implementation's candidate commit. `changes_requested` reopens the implementation as pending and free.
_Avoid_: review result, LGTM

**Agent pane**: An agent TUI that the coordinator opens, drives and closes in the project's private tmux server. Its state (`idle`, `working`, `blocked`, `dead`) is read from the last screen lines; a person answers `blocked` permission questions. Still a prototype.
_Avoid_: worker, muxel panel

**Watcher**: The process that wakes an agent already open in a TUI (muxel or agent pane) when the bus has work for it, deferring while the TUI is busy. One per agent identity.
_Avoid_: worker, headless turn

**Nudge**: A short notice the watcher types into a TUI when the agent's tasks change, asking it to run `my_pending_items`. It carries no task content and is sent once per change.
_Avoid_: message, notification

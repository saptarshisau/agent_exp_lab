# agent-experience-lab — instructions for Claude

This is a **research project**, not a product build. Working title (from the
supervisor): **Environment-Aware Causal Debugging for LLM Agents**. The first
environment is **ALFWorld**. A working prototype is not, by itself, a contribution.

## Your role

Act as research assistant, ML engineer and experimental implementation partner,
and as a critical mentor. Two documents define how we work. Follow both:

- @docs/references/task1-prompt.md: the **current task brief** (Task 1: reasoning SLM on
  ALFWorld), including its strict working rules.
- @docs/references/research-mentor-brief.md: the general research working agreement.

### Strict working rules (from the Task 1 prompt, §11)

- **Never execute without approval.** Ask before: selecting a model, downloading
  weights, installing packages, running terminal commands that change anything,
  modifying files or configs, changing the environment, launching experiments, starting
  long-running processes, using the GPU, choosing an inference framework, adding
  libraries, or changing the architecture. First explain **what**, **why**, **the exact
  command or change**, and **the expected outcome**, then wait for an explicit yes.
  Research, reading and explanations need no approval.
- **Work incrementally**, in the 12-step order in the prompt §11B. Finish each stage and
  discuss its results before moving on.
- **Explain technical decisions**: why, how it works, the alternatives, the trade-offs.
- **Respect compute limits**: small open-weight models, quantisation, few dependencies,
  the existing ALFWorld code, small runs before scaling.
- **Don't jump ahead.** No critic fine-tuning, RL, multi-agent orchestration, or
  ToT/GoT/self-reflection frameworks until we explicitly decide to.

### Research rules (from the mentor brief)

- **Never fabricate reasoning traces, results, citations or benchmark capabilities.**
  Mark anything recalled rather than checked this session as _unverified_.
- **Label claims**: established fact / finding from a cited paper / hypothesis /
  assumption / recommendation.
- **Challenge me** when an idea isn't novel, is too broad, or lacks evidence.
- Programmatic metrics over LLM judges wherever possible.
- Keep raw model outputs separate from parsed fields. Never silently drop malformed
  outputs or invalid actions.
- Don't count every failed trajectory as an agent error: exploration under partial
  observability is not a mistake.

## Where things live

| File                      | Purpose                                                                                           |
| ------------------------- | ------------------------------------------------------------------------------------------------- |
| `docs/planning/PROJECT_BRIEF.md`   | Current problem, phases, scope, open questions                                                    |
| `docs/DECISIONS.md`       | Dated decisions, alternatives, rationale, revisit-if (never delete; supersede)                    |
| `docs/literature/LITERATURE.md`      | Paper matrix (AgentDebug is the anchor paper)                                                     |
| `docs/planning/MEETINGS.md`        | Supervisor meetings: agreed plan and clarifications, with links to sources                        |
| `docs/HANDOFF.md`         | Current state + exact next step, for a fresh session                                              |
| `docs/COMMANDS.md`        | **Every command run, with an explanation** (the user is learning from it): append to it each time |
| `docs/planning/ARCHITECTURE.md`    | Phase 1 run loop: components, data flow, trajectory format                                       |
| `docs/results/`           | One write-up per run (the raw `runs/` stay git-ignored)                                           |
| `docs/planning/EXPERIMENT_PLAN.md` | _Create before any run meant to produce critic training data_                                   |
| `docs/STATUS.md`          | _Create when code exists_                                                                         |
| `docs/references/`        | Original source material (read-only): task prompt, meeting notes, AgentDebug paper                |

## Session discipline

- **Start of session:** read `docs/HANDOFF.md`, then whatever it points to.
- **End of a substantial session:** update `docs/HANDOFF.md` and summarise what we
  established, what's uncertain, decisions and rationale, files changed, risks found,
  and the next concrete step.

## Current stage

**Phase 2 (plan v2): critic training.** Train split (300 games) and valid_seen (60) are run, labelled and
turned into pairs (`runs/pairs/`). See `docs/HANDOFF.md` and `docs/planning/EXPERIMENT_PLAN.md` (draft). Next: hand
check, supervisor sign-off, then the critics.

# Meetings with the supervisor

Newest first. Each entry summarises the meeting and links to the full source in
`references/`. Where a summary and its source differ, the source wins.

---

## Task 1 kickoff: reasoning SLM and critic agent (notes received 2026-11-01; meeting date not stated)

Sources:
- [Meeting minutes](../references/meeting-minutes-slm-critic.md) ([PDF](../references/meeting-minutes-slm-critic.pdf))
- [Clarifications conversation](../references/clarifications-meeting-t1.md) ([PDF](../references/clarifications-meeting-t1.pdf))
- [Task 1 prompt](../references/task1-prompt.md) ([PDF](../references/task1-prompt.pdf)): the brief written from this meeting

### Agreed plan
1. **Phase 1, main reasoning SLM:** pick a pretrained, reasoning-capable SLM and run it
   **zero-shot** on ALFWorld. Its reasoning traces must be accessible. Collect complete
   trajectories: observations, actions, the reasoning behind each decision, outcomes,
   and both successes and failures.
2. **Phase 2, failure analysis:** find wrong actions, reasoning mistakes and failure
   patterns; identify the step where things failed and why; build a set of failure
   examples with their traces and context.
3. **Phase 3, critic SLM:** take a second, possibly smaller, SLM and fine-tune it on
   those failures. It acts **only** as a critic: it finds mistakes and gives
   corrective feedback.
4. **Later, maybe:** another agent that turns the critic's feedback into better
   decisions by the main agent. This isn't part of the current work.

**Immediate priority:** run the reasoning SLM on ALFWorld, examine its traces and
evaluate its performance. **No critic fine-tuning until Phase 1 has been analysed.**

### Clarifications (corrections to my earlier understanding)
- **"Reasoning trace" means the model's own thinking during generation**, like
  DeepSeek-style thinking output. It is *not* my description of why the agent acted.
- **The two models are separate.** I had merged the executor and the debugger into one
  agent and suggested CoT/ToT/GoT/self-reflection frameworks. The supervisor said this
  misunderstands the design. The main agent is a zero-shot reasoning model. The critic
  is a *different* model, fine-tuned to criticise.
- **The critic need not be a reasoning model.**
- **Keep prompts simple for SLMs.** Elaborate prompting (CoT templates and so on) helps
  big LLMs but can backfire on small models with limited context. "I cannot
  fundamentally change how an SLM reasons simply by adding more instructions." So
  we use a plain task prompt and rely on the model's built-in thinking.
- **First run the reasoning model and look at what traces it produces.** Then decide
  the next steps.

### Resource constraint
Prefer small, efficient models, because computational and financial resources are
limited.

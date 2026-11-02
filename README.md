# agent-experience-lab

Research project: **Environment-Aware Causal Debugging for LLM Agents** (working title).

The plan has two agents, built in stages:

1. **Main agent:** a pretrained, reasoning-capable small language model (SLM) runs ALFWorld
   tasks zero-shot. We record its reasoning traces and full trajectories.
2. **Critic agent** (later): a separate, possibly smaller model, fine-tuned on the main
   agent's failures to find the wrong step and give corrective feedback.

The anchor paper is AgentDebug ([arXiv:2509.25370](https://arxiv.org/abs/2509.25370)).

**Status:** Task 1, Phase 1. Main agent: Qwen3-4B (Ollama, thinking mode). Runner:
`src/run_alfworld.py`. Run 2: 13/20 ALFWorld tasks succeeded, with thinking traces captured
at every step ([results](docs/results/run2-20tasks-50steps.md)).

## Start here

1. [`docs/HANDOFF.md`](docs/HANDOFF.md): where things stand and the next step
2. [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md): problem, phases, scope
3. [`docs/MEETINGS.md`](docs/MEETINGS.md): what the supervisor agreed and clarified
4. [`docs/DECISIONS.md`](docs/DECISIONS.md): what we decided and why
5. [`docs/LITERATURE.md`](docs/LITERATURE.md): related work

Original material: [`docs/references/`](docs/references/).

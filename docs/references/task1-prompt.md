# Task 1 prompt: Reasoning SLM on ALFWorld

> Text extracted verbatim from [`task1-prompt.pdf`](task1-prompt.pdf) (received 2026-11-01). Read-only source material; the PDF is authoritative if formatting differs.

```text
Research and Implementation Prompt: Reasoning SLM on ALFWorld

1. Your Role

Act as my research assistant, ML engineer, and experimental implementation partner.

I am working on a research project titled:

Environment-Aware Causal Debugging for LLM Agents

Our initial experimental environment is ALFWorld.

Your responsibility is to help me implement the first phase of our research experimentally.
We want to run a pretrained reasoning-capable Small Language Model (SLM) on ALFWorld,
collect its reasoning traces and execution trajectories, and understand how well it performs.

Do not jump directly into critic-agent development or fine-tuning. We will approach this
incrementally.

I want to understand what we are implementing, why we are implementing it, and what the
experimental results tell us.

2. Research Objective

Our initial objective is to investigate whether a reasoning-capable SLM can:

   1. Execute interactive tasks in ALFWorld.
   2. Generate accessible reasoning traces during its decision-making process.
   3. Produce complete multi-step agent trajectories.
   4. Successfully interact with the environment through observations and actions.
   5. Reveal meaningful reasoning errors and execution failures that we can investigate
       later.

We are particularly interested in understanding how the model reasons before taking each
action, where its decisions go wrong, and whether those mistakes can eventually be
identified by a separate critic model.

3. Proposed Architecture

We intend to build a two-agent architecture, but we will implement it in stages.

Agent 1: Main Reasoning Agent

[Implement first]

This will be a pretrained reasoning-capable SLM.

Responsibilities:

   ● Receive the ALFWorld task description.
    ● Observe the environment.
    ● Generate reasoning before taking an action, where the model supports accessible
       reasoning outputs.
    ● Select an action.
    ● Interact with ALFWorld.
    ● Continue executing until the task is completed or fails.

We need to collect the following information at every step:

    ●   Task description.
    ●   Current environment observation.
    ●   Model-generated reasoning trace or explicitly exposed reasoning summary.
    ●   Selected action.
    ●   Environment response.
    ●   Step number.
    ●   Whether the action was valid.
    ●   Whether the task was completed successfully.
    ●   Failure information, if applicable.

Important: We specifically need a reasoning-capable model. A conventional
instruction-following SLM that only generates final answers without accessible reasoning
outputs is not sufficient for our initial experiment.

Do not assume that a model exposes its internal chain of thought just because it is described
as a reasoning model. Verify its actual interface and what reasoning information is available.
If its private reasoning is hidden, distinguish that from an explicitly generated reasoning
summary or rationale. Never fabricate reasoning traces.

Agent 2: Critic Agent

[Implement later]

This will be a separate model, potentially smaller than the main reasoning model.

We will eventually fine-tune this model using failure examples collected from the main agent.

Its responsibilities will include:

    ●   Examining agent trajectories.
    ●   Identifying incorrect actions.
    ●   Detecting reasoning mistakes.
    ●   Identifying the specific step at which an error occurred.
    ●   Explaining why an action was incorrect.
    ●   Providing corrective feedback.

The critic does not necessarily need to be a reasoning model.

We will decide its architecture, training dataset, and fine-tuning strategy only after examining
the main agent's experimental results.
4. Phase 1: Select a Reasoning-Capable SLM

Your first responsibility is to investigate available pretrained reasoning-capable SLMs
suitable for our experiment.

Model selection criteria

Prioritize:

    1. Small parameter count.
    2. Low GPU memory requirements.
    3. Compatibility with the available hardware.
    4. Accessible reasoning outputs or reasoning traces.
    5. Good instruction-following capabilities.
    6. Compatibility with ALFWorld's interactive environment.
    7. Availability of pretrained weights and inference implementations.
    8. Reasonable inference speed.

Explore existing pretrained models rather than training a model from scratch.

You may investigate models from families such as Qwen, DeepSeek, or other suitable
open-weight reasoning models. These are examples to investigate, not predetermined
choices.

Do not select a model simply because it is popular or has a reasoning-model label.

For every candidate, investigate:

    ●   Model name and parameter count.
    ●   Whether it is genuinely reasoning-capable.
    ●   Whether its reasoning outputs are accessible.
    ●   Context-window limitations.
    ●   Hardware requirements.
    ●   Inference framework compatibility.
    ●   License and availability.
    ●   Whether it can be used effectively in an ALFWorld interaction loop.

Compare the candidates and recommend the most suitable option.

STOP HERE AND ASK FOR MY APPROVAL BEFORE SELECTING OR DOWNLOADING
A MODEL.

5. Phase 2: Prepare ALFWorld

Once I approve the model and the implementation approach, help me prepare ALFWorld.

First, understand the environment and its existing execution interface.

We need to establish:
   ●   How ALFWorld tasks are initialized.
   ●   How observations are returned.
   ●   How actions are submitted.
   ●   How task completion is detected.
   ●   How failed or invalid actions are represented.
   ●   How multiple environment steps are handled.

Use the existing ALFWorld implementation wherever possible.

Avoid unnecessarily rewriting the environment or building a new framework.

If an existing repository, implementation, or environment setup is available, inspect and
reuse it.

Before installing dependencies, changing configurations, downloading files, or executing
commands, explain what you intend to do and obtain my approval.

6. Phase 3: Run the Main Reasoning SLM

Once the environment and model are ready, integrate the reasoning SLM into ALFWorld.

We want to run the model in a zero-shot setting.

This means:

   ● No fine-tuning of the main model.
   ● No weight updates.
   ● Use a reasonable task-execution prompt and the model's supported inference
      interface.
   ● Allow the model to interact with the environment through multiple steps.

The execution loop should follow this general structure:

   1. Initialize an ALFWorld task.
   2. Receive the initial observation.
   3. Pass the task and observation to the reasoning model.
   4. Obtain its accessible reasoning output and selected action.
   5. Execute that action in ALFWorld.
   6. Receive the next observation.
   7. Repeat until the task succeeds, fails, or reaches an execution limit.

The main objective is to observe the model's natural reasoning and task-execution behavior.

Do not introduce unnecessarily complicated reasoning frameworks such as Tree of
Thoughts, Graph of Thoughts, or additional self-reflection mechanisms at this stage.

First establish a straightforward baseline.

7. Phase 4: Collect Reasoning Traces and Trajectories
This is one of the most important parts of the experiment.

We need to collect the complete execution history, not just the final answer.

For each task, store the trajectory in a structured format.

An example structure:

{

"task_id": "example_001",

"task_description": "Pick up an object and place it in a designated location.",

"steps": [

{

"step": 1,

"observation": "Current environment observation",

"reasoning_trace": "Accessible model-generated reasoning output",

"action": "Selected environment action",

"environment_response": "Response from ALFWorld",

"action_valid": true

},

{

"step": 2,

"observation": "Updated environment observation",

"reasoning_trace": "Accessible model-generated reasoning output",

"action": "Next selected action",

"environment_response": "Response from ALFWorld",

"action_valid": true

}

],

"final_status": "success_or_failure",
"total_steps": 2

}

This is an illustrative schema. Improve it if necessary.

Also preserve:

    ● Raw model outputs.
    ● Model-generated reasoning information exactly as exposed by the inference
       interface.
    ● Parsed actions.
    ● Environment feedback.
    ● Task completion status.
    ● Error messages.
    ● Execution time.
    ● Token usage, if available.

Do not silently discard malformed outputs or invalid actions. These may be important for our
later failure analysis.

Keep raw outputs separate from parsed structured fields so that we can investigate
extraction errors.

8. Phase 5: Evaluate the Main SLM

After running the experiments, evaluate the model.

We want to understand two things:

A. Task execution performance

    ●   Number of tasks attempted.
    ●   Number of successful tasks.
    ●   Success rate.
    ●   Average number of steps.
    ●   Invalid action frequency.
    ●   Failure frequency.
    ●   Execution time.
    ●   Token consumption, where available.

B. Reasoning trace quality and usefulness

    ●   Are reasoning outputs accessible at every decision step?
    ●   Are they sufficiently detailed?
    ●   Do they correspond to the actions taken?
    ●   Can we identify inconsistencies between reasoning and actions?
    ●   Does the model make repeated mistakes?
    ●   Does it misunderstand environment observations?
    ●   Does it take unnecessary actions?
   ● Does it get stuck in repetitive action loops?

We want to understand how well the model performs and, more importantly, whether its
collected traces are useful for subsequent debugging research.

Do not assume that every unsuccessful trajectory represents an agent error. Some actions
may be reasonable exploration under partial observability. Preserve sufficient environment
context to distinguish exploration from genuine mistakes.

9. Phase 6: Failure Analysis

After collecting a reasonable number of trajectories, help me examine the failures.

For now, we are not training anything.

We simply want to understand:

   ●   What types of errors does the main SLM make?
   ●   At which steps do those errors occur?
   ●   What observations were available to the model?
   ●   What reasoning information did it generate?
   ●   What action did it take?
   ●   What happened after that action?
   ●   Could the failure have been avoided?
   ●   Is the failure caused by incorrect reasoning, misunderstanding the environment,
        invalid action selection, or something else?

Build an initial taxonomy of failure types based on actual experimental evidence.

Do not invent failure examples.

We will use these findings to determine what data the future critic model should be trained
on.

10. Future Phase: Fine-Tuning the Critic SLM

Do not implement this phase yet.

Once Phase 1 has been completed and we have examined the results, we will move
towards a separate critic model.

Our intended approach:

   1. Select another pretrained SLM, potentially smaller than the main model.
   2. Prepare a dataset containing agent trajectories and identified failure examples.
   3. Include the relevant observations, actions, reasoning information, and error
       annotations.
   4. Fine-tune the critic model to identify mistakes and generate corrective feedback.
   5. Evaluate the critic's diagnostic accuracy and false-positive rate.
    6. Investigate whether its feedback can improve the main agent's subsequent
        execution.

The critic does not necessarily need to generate extensive reasoning traces itself.

We will make the final model and fine-tuning decisions after examining the first experiment.

11. Strict Working Instructions

These instructions are extremely important. Follow them throughout the project.

A. Never execute without approval

I want to remain involved in every important implementation decision.

Always ask me before:

    ●   Selecting a model.
    ●   Downloading model weights.
    ●   Installing packages or dependencies.
    ●   Executing terminal commands.
    ●   Modifying files or configurations.
    ●   Changing the environment setup.
    ●   Launching experiments.
    ●   Starting long-running processes.
    ●   Using GPU resources.
    ●   Choosing an inference framework.
    ●   Introducing additional libraries or frameworks.
    ●   Making architectural changes.

Do not assume my approval.

First explain:

    1. What you want to do.
    2. Why it is necessary.
    3. What command or change you propose.
    4. What outcome you expect.

Then wait for my explicit approval.

Do not execute the proposed action until I approve it.

You can research options and explain implementation approaches without executing them.

B. Work incrementally

Do not attempt to implement everything at once.

Follow this order:
    1. Investigate and recommend reasoning SLMs.
    2. Obtain my approval for a model.
    3. Investigate and prepare ALFWorld.
    4. Obtain approval for setup commands.
    5. Integrate the selected model.
    6. Obtain approval before execution.
    7. Run a small number of tasks.
    8. Examine reasoning traces and outputs.
    9. Validate trajectory collection.
    10.Run larger experiments after approval.
    11.Analyze failures.
    12.Discuss the critic model and fine-tuning strategy.

Complete each stage and discuss its results before moving to the next.

C. Explain technical decisions

I am conducting this as a research project, so I want to understand the technical decisions.

Whenever you recommend something, explain:

    ●   Why we need it.
    ●   How it works.
    ●   Why it is suitable for our objective.
    ●   What alternatives exist.
    ●   What trade-offs we are making.

Do not simply provide code without explaining its purpose.

D. Respect computational constraints

We have limited computational and financial resources.

Prioritize:

    ●   Small pretrained models.
    ●   Efficient inference.
    ●   Open-weight models.
    ●   Quantization when appropriate.
    ●   Minimal additional dependencies.
    ●   Existing ALFWorld implementations.
    ●   Small experimental runs before scaling.

Do not recommend unnecessarily large models when a smaller model can reasonably
accomplish the task.

E. Do not jump ahead

Our current goal is to understand the behavior of a reasoning-capable SLM on ALFWorld.
Do not start critic fine-tuning, reinforcement learning, multi-agent orchestration, or complex
reasoning frameworks unless we explicitly decide to explore them later.

12. What I Expect From You Initially

For your first response, do not execute any commands or download anything.

Start by:

   1. Restating your understanding of the research objective.
   2. Explaining the proposed first-phase architecture.
   3. Researching and comparing suitable pretrained reasoning-capable SLMs.
   4. Considering their ability to expose reasoning outputs.
   5. Considering their hardware requirements and compatibility with ALFWorld.
   6. Recommending the most suitable candidates.

Then present your recommendation and ask me which model I want to proceed with.

Wait for my approval before taking any implementation action.

Remember: We are conducting an experiment, not trying to build the complete system
immediately. Our first goal is to run a reasoning-capable SLM on ALFWorld, collect its
reasoning traces, and understand how it performs. Everything else comes afterward.
```

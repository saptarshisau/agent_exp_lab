# Environment-Aware Causal Debugging for LLM Agents

**Working draft, 27 December 2026.** Saptarshi Sau and Ankit Roy, Department of Information Technology, Jadavpur University.

This draft follows the work in the order we did it. All results were computed from the saved run files. Statements marked *hypothesis* have not been tested. The last experiment (Section 9.5) is still running.

**Contents:** [1 Summary](#1-summary) · [2 Problem](#2-problem-and-related-work) · [3 Environment and data](#3-environment-and-data) · [4 Zero-shot agent](#4-step-1-the-zero-shot-agent) · [5 Error taxonomy](#5-step-2-finding-and-naming-the-mistakes) · [6 Oracle test](#6-step-3-the-oracle-test) · [7 Trained critic](#7-step-4-training-a-critic) · [8 Live test and the sticking point](#8-step-5-the-live-test-and-where-we-got-stuck) · [9 Small model as main agent](#9-step-6-the-06b-model-as-the-main-agent) · [10 Findings](#10-what-we-have-found-so-far) · [11 Limitations](#11-limitations) · [12 Next steps](#12-where-we-stand-and-what-comes-next) · [Appendix](#appendix)

---

## 1. Summary

A language model agent that works over many steps can lose a whole task through one early mistake. We study whether such mistakes can be found at the step where they happen, named, and corrected before they are carried out.

1. We ran Qwen3-4B zero-shot on ALFWorld, a text-based household environment, and saved every observation, reasoning trace and action.
2. We built a program that replays each game and labels every step as correct or as one of six error types.
3. An oracle test on 12 fixable failures showed that specific feedback at the wrong step rescued 10, while asking the agent again rescued 1.
4. We fine-tuned Qwen3-0.6B as a critic. On 60 games in unseen rooms, it raised the 4B agent from 40 to 57 wins.
5. **Hand-written if-else rules reached 55 wins on the same games.** We therefore cannot claim that a trained critic is better than rules.
6. We are now testing a different question: can a 0.6B model be the *main agent*? After fine-tuning on the 4B's good moves it won 10 of 20 validation games, against 11 for the 4B and 0 for the untrained 0.6B. However, it ignored corrective feedback 93% of the time. We are retraining it to use feedback.

## 2. Problem and related work

### 2.1 Research question

> Can typed, step-level feedback, based on what the environment shows, help a small language model agent recover from its own mistakes, and what does the agent need in order to use it?

"Environment-aware" means that errors are defined by the state of the environment, not by another language model's opinion. "Causal" refers to our aim of finding the step that leads to failure. Our strongest causal evidence so far is the oracle test, where we replay a game to its error, change only the feedback, and compare outcomes.

### 2.2 The two papers we build on

**AgentDebug** (Zhu et al., 2025, [arXiv:2509.25370](https://arxiv.org/abs/2509.25370)) defines a taxonomy of 17 agent errors, finds the critical one in a failed run, gives feedback and re-runs from that step. Its debugger is a prompted GPT-4.1, which is stronger than the agents it debugs. We ask whether small models or simple rules can do the job.

**Accurate Failure Prediction in Agents Does Not Imply Effective Failure Prevention** (Vasudev et al., 2026, [arXiv:2602.03338](https://arxiv.org/abs/2602.03338)), which our notes call the *Intervention Paradox* paper. It trains a Qwen3-0.6B critic on whole-game outcomes. The critic predicts failure well (AUROC 0.936), but its interventions gain only 2.8 percentage points on ALFWorld and cost 26 points for one model.

### 2.3 What this means for novelty

A small fine-tuned critic is therefore not new. Rule-based classes for ALFWorld failures also exist (ACCORD, [arXiv:2606.16432](https://arxiv.org/abs/2606.16432)). What we add is a comparison that keeps the agent and games fixed and changes the kind of help: typed step-level feedback from a trained model, the same kind of feedback from rules, a generic warning, and no help. Among the papers we checked, we found none that tests whether a critic benefits from reading the agent's reasoning trace.

## 3. Environment and data

### 3.1 ALFWorld

ALFWorld describes a home in text. The agent receives a task and a room description, then acts with commands such as `go to fridge 1` or `take apple 1 from countertop 1`. It cannot see inside closed containers or places it has not visited, so it must explore. An unsuccessful search is therefore not automatically an error.

### 3.2 Game types

| Type | Example task | What it requires |
|---|---|---|
| Pick and place | Put some cd on diningtable | Find, take, place |
| Look under a lamp | Look at bowl under the desklamp | Find, take, carry to the lamp, switch it on |
| Clean and place | Put a clean mug in coffeemachine | Find, clean at a sink, place |
| Heat and place | Put a hot potato in garbagecan | Find, heat in the microwave, place |
| Cool and place | Put a cool plate in shelf | Find, cool in the fridge, place |
| Pick two and place | Put two spraybottle in garbagecan | Do pick and place twice |

### 3.3 Data splits

| Split | Rooms | Available | Used | Per type | Purpose |
|---|---|---|---|---|---|
| Train | Training rooms | 3,553 | 300 | 50 | Collect behaviour and train models |
| Validation, seen | Also in training | 140 | 60 | 10 | Choose checkpoints and thresholds |
| Validation, unseen | Not in training | 134 | 60 | 10 | Final test |

The first 20 unseen-room games were our pilot, and they influenced the error types. We therefore also report the 40 games that did not.

## 4. Step 1: the zero-shot agent

**Model.** Qwen3-4B, 4-bit, run through Ollama on an Apple M3 Pro laptop with 18 GB of memory. We chose it because it fits the machine and returns its reasoning separately from its answer.

**Zero-shot** means no fine-tuning and no solved examples in the prompt. At each step the model sees the task, the first observation, its full history and the allowed actions, and replies with one action. A game ends on success or after 50 steps. Invalid actions are recorded and never corrected.

| Run | Games | Won | Success | Hours |
|---|---|---|---|---|
| Smoke test (30-step limit) | 5 | 3 | 60% | 2.2 |
| Pilot | 20 | 13 | 65% | 9.5 |
| Train | 300 | 167 | 56% | 169.9 |
| Validation, seen rooms | 60 | 34 | 57% | 35.1 |
| Validation, unseen rooms (includes the pilot) | 60 | 40 | 67% | 31.8 |

Success depends strongly on the type of game:

| Type | Train (of 50) | Seen (of 10) | Unseen (of 10) |
|---|---|---|---|
| Pick and place | 47 | 10 | 10 |
| Look under a lamp | 19 | 5 | 6 |
| Clean and place | 25 | 4 | 5 |
| Heat and place | 30 | 3 | 7 |
| Cool and place | 19 | 6 | 6 |
| Pick two and place | 27 | 6 | 6 |

**What the pilot failures showed.** In its 7 lost games the agent rarely produced badly formatted output. It saw the target and did not act, took the wrong object, or never found the target. Six of the seven ended in a loop. In the lamp games it often believed that the object had to lie physically under the lamp. The runs were almost deterministic with a fixed seed: the first five pilot games repeated the smoke test action for action.

## 5. Step 2: finding and naming the mistakes

### 5.1 The labeller

The labeller replays a saved game in ALFWorld and asks the environment's planner how many steps remain before and after each action. It uses no language model and never reads the reasoning trace. The replays matched the original runs exactly.

### 5.2 The taxonomy

| Code | Error | Rule in plain words |
|---|---|---|
| E1 | Loop | The same action gives the same result for the third time without progress |
| E2 | Impossible action | The action is not allowed now, or nothing happens |
| E3 | Wrong object | The agent takes an object of a type the task does not need |
| E4 | Ignored target | The target can be taken here, and the agent leaves or undoes progress |
| E5 | Missed goal action | A needed action on the target is possible here, and the agent leaves or undoes progress |
| E6 | Skipped transformation | The target is placed before being cleaned, heated or cooled |

Two more labels are kept apart from the errors. **OK** includes reasonable exploration. **R** marks a step that moves away from the goal without a rule to explain it. We used R to look for missing error types.

### 5.3 How the taxonomy settled

E1 to E5 came from the pilot. Reading the R steps of the first training games revealed a repeated pattern, which became E6. Two further batches (games 26–76) showed nothing new, so we froze the list. We later corrected E1, which missed loops that began after some progress; the correction changed 503 steps.

### 5.4 What the labels show

| Label | Train steps | Seen-room steps | First error in lost train games |
|---|---|---|---|
| OK | 6,335 | 1,292 | – |
| E1 loop | 2,472 | 474 | 24 |
| E2 impossible action | 336 | 107 | 36 |
| E3 wrong object | 85 | 15 | 38 |
| E4 ignored target | 231 | 32 | 9 |
| E5 missed goal action | 247 | 33 | 10 |
| E6 skipped transformation | 131 | 38 | 12 |
| R unexplained | 72 | 16 | 2 |

The most frequent error is not the most frequent *first* error. Loops dominate the step counts, but a lost game most often starts with a wrong object or an impossible action. This supports looking for the first error and not only the most visible one. Two of the 133 lost games contain no labelled error, and five games are only partly labelled because the planner was too slow.

## 6. Step 3: the oracle test

**Why we ran it.** Training a critic is pointless if the agent cannot use feedback. Before training anything, we tested the best feedback we could produce.

**Design.** Of the 26 failures in the first 50 training games, we selected 12 where correcting the first real error could plausibly change the outcome. About 11 of the 26 were failed searches that error feedback cannot repair. We replayed each game to its error, stopped the wrong action before execution, and continued under one of three conditions.

| Condition | What the agent received | Games rescued |
|---|---|---|
| A: specific feedback | What was wrong with this action | 10 of 12 |
| B: generic warning | A warning without a reason | 8 of 12 |
| C: ask again | No feedback | 1 of 12 |

Both kinds of feedback beat asking again (exact McNemar test: A against C, p = 0.004; B against C, p = 0.016). The difference between A and B is not significant (p = 0.63).

**The decision it supported.** The agent can recover if it is interrupted at the right step, and simply trying again is not enough. This justified training a critic. It also suggested that *when* the critic speaks may matter as much as *what* it says (*hypothesis*).

## 7. Step 4: training a critic

### 7.1 Critics compared

A critic reads the task, the last five steps, the allowed actions and the proposed action, and judges the action **before** it is executed.

| ID | Critic | What it tests |
|---|---|---|
| B0 | None | Does a critic help at all? |
| B1 | If-else rules using only visible information | Is training needed? |
| B2 | Qwen3-0.6B, prompted, untrained | Is fine-tuning needed? |
| B4 | Qwen3-0.6B trained on game outcome; gives a generic warning | Does typed, step-level feedback matter? |
| C1 | Qwen3-0.6B trained on our typed labels, reads the reasoning trace | Our critic |
| C2 | C1 without the reasoning trace | Does the trace help? |

### 7.2 Fine-tuning

We used **LoRA** (Low-Rank Adaptation), which adds a small set of trainable weights and leaves the original model frozen. About 1.7% of the parameters were trained. Long loops were capped at three examples each so that E1 would not dominate, which left 8,121 training steps. C1, C2 and B4 were each trained with two seeds. The alarm threshold was set so that at most 5% of correct steps raise an alarm. Settings are in the [Appendix](#a-training-settings).

### 7.3 Offline results on the 60 seen-room games

| Critic | Error F1 | Macro-F1 over types | First error found exactly |
|---|---|---|---|
| B1 rules | **0.95** | **0.92** | **95%** |
| C1 with trace (seeds 0 / 1) | 0.91 / 0.91 | 0.76 / 0.75 | 63% / 72% |
| C2 without trace | 0.91 / 0.90 | 0.75 / 0.75 | 77% / 67% |
| B2 untrained | 0.01 | 0.12 | 0% |

B4 predicts a different thing, whether the game will fail, with an AUROC of 0.79 and 0.82.

- **Fine-tuning works.** The untrained model finds almost no errors.
- **The reasoning trace has not helped.** C1 and C2 score nearly the same.
- **The rules score higher than the trained critic.** This is partly built in: the labels come from similar rules, so B1 is close to the source of the answers.

## 8. Step 5: the live test, and where we got stuck

### 8.1 Design

The unchanged 4B agent plays 60 unseen-room games while a critic checks each proposed action. On an alarm, the action is held back, the agent sees the feedback and chooses once more, and that second choice is executed. Until the first alarm the agent sees exactly what it saw when playing alone, so we reuse those recorded steps.

### 8.2 Results

| Setup | Won | Rescued | Harmed | p against B0 | Won, 40 new games |
|---|---|---|---|---|---|
| B0: agent alone | 40/60 | – | – | – | 27/40 |
| B4: generic warning | 40/60 | 1 | 1 | 1.0 | 27/40 |
| B1: if-else rules | 55/60 | 17 | 2 | 0.0007 | 38/40 |
| **C1: trained critic** | **57/60** | **19** | **2** | **0.0002** | 38/40 |

*Rescued* games were lost by the agent alone and won with the critic; *harmed* games are the reverse. p-values are from exact McNemar tests.

### 8.3 What it supports

Typed, step-level feedback clearly helped. C1 also beat the outcome-trained critic B4 (p = 0.0002). B4, however, raised alarms in only 7 games, against 39 for C1, so this comparison does not separate better timing from better content.

### 8.4 The sticking point: 55 against 57

C1 won 4 games that the rules lost, and the rules won 2 that C1 lost. This difference could easily be chance (p = 0.69), and on the 40 new games the two are equal.

We see three reasons:

1. **The mistakes are simple and visible.** Loops, wrong objects and skipped steps can be written as conditions.
2. **The critic learned from rule-like labels.** It can approach those rules but has little reason to exceed them.
3. **There is little room left.** At 55 of 60, only five games remain to be won.

### 8.5 Ways forward for the critic

- **Test on more games.** We used 60 of the 134 unseen-room games. If the present rates held on all 134, we would expect roughly 9 games against 4, which would still not be significant (p ≈ 0.27). More games would give a more precise estimate but probably would not separate the two.
- **Test where rules should fail:** another environment, new wording, or errors that show in the reasoning before the wrong action happens.
- **Separate timing from content** by giving C1's alarms with a generic message.

We have set these aside for now to explore the next question, which came directly from this result.

## 9. Step 6: the 0.6B model as the main agent

### 9.1 The question

If simple feedback lifts a 4B agent this much, could a much smaller agent do the job? We now fine-tune Qwen3-0.6B to *play*, and then repeat the same comparisons. The critic is unchanged; the player is a separate copy of the model.

**Hypotheses**

- **P-H1:** A fine-tuned 0.6B agent with feedback can match the 4B agent playing alone.
- **P-H2:** Learning from the 4B's reasoning helps a small agent more than learning from actions alone.

### 9.2 Training data

The 4B's 167 won training games contain 3,436 steps. We kept the 2,829 labelled OK, so here the taxonomy acts as a filter. The model learns by imitation: given what the 4B saw, predict what it did.

| Player | Learns to write | Examples | Status |
|---|---|---|---|
| **P1** | The action | 2,758 | Trained and tested |
| P2 | The 4B's reasoning, then the action | 1,403 | Data ready |
| P1-matched | The action, on exactly P2's steps | 1,403 | Data ready |

P2 has fewer examples because long reasoning exceeds our 2,304-token limit. It keeps only 36 of 197 lamp steps. P1-matched exists so that P2 can be compared on equal data.

### 9.3 P1 playing alone

First 20 seen-room validation games. The unseen-room games stay reserved for the final test.

| Player | Won | Invalid actions | Seconds per step |
|---|---|---|---|
| Qwen3-4B, zero-shot | 11/20 | 49 of 684 | 60.5 |
| **P1, fine-tuned 0.6B** | **10/20** | 28 of 720 | **0.6** |
| Qwen3-0.6B, untrained, no reasoning | 0/20 | 813 of 1,000 | 0.4 |
| Qwen3-0.6B, untrained, with reasoning | 0/20 | 554 of 1,000 | 8.5 |

| Type | 4B | P1 |
|---|---|---|
| Pick and place | 4/4 | 4/4 |
| Look under a lamp | 1/4 | 0/4 |
| Clean and place | 1/3 | 0/3 |
| Heat and place | 1/3 | 3/3 |
| Cool and place | 2/3 | 1/3 |
| Pick two and place | 2/3 | 2/3 |

Fine-tuning turned a model that won nothing into one close to the 4B, at about one hundredth of the time per step. Much of that speed comes from not writing any reasoning. Twenty games cannot show that the two are equal. In 7 of P1's 10 losses, the first error our rules catch is a loop, such as repeating `examine cd 1` until the steps run out.

### 9.4 P1 with the rules: feedback is ignored

Loops are what the rules catch best, so we expected them to help. They did not.

| | 4B with rules (60 unseen games) | P1 with rules (20 seen games) |
|---|---|---|
| Wins, alone → with rules | 40 → 55 | 10 → 9 |
| Alarms | 293 | 306 |
| Same action chosen again after feedback | 3 (1%) | **285 (93%)** |

The rules detected the errors, but P1 repeated the rejected action. In one game it was told that `examine cd 1` had given the same result 15 times and to try something different, and it chose `examine cd 1` again.

This separates two abilities that the 4B experiments had hidden: **detecting an error, and being able to use the correction.** A likely cause is that P1's training contained only good moves and no feedback messages (*hypothesis*).

### 9.5 Current experiment: teaching P1 to use feedback (running)

We added **2,017 correction examples**. Each shows a situation, a wrong action, the checker's feedback and a correct action. The player never sees or writes the error codes.

| | E1 | E2 | E3 | E4 | E5 | E6 | Total |
|---|---|---|---|---|---|---|---|
| Corrections | 400 | 400 | 400 | 302 | 400 | 115 | 2,017 |

Of these, 1,098 come from the 4B's own mistakes, and 919 pair a good step with a wrong action that the rules would flag. The correct action never relies on hidden information. With the good moves, the new training set has 4,775 examples.

The new model plays the same 20 games alone and with the rules. We will call it a success if it stops repeating rejected actions **and** wins more games with the rules than alone. A follow-up with reworded feedback will check that it has not simply memorised our sentences.

**Result: pending.**

## 10. What we have found so far

| Finding | Evidence | Strength |
|---|---|---|
| Feedback at the wrong step rescues games; asking again does not | Oracle test, 10 and 8 against 1 of 12 | Significant, small and selected sample |
| Typed, step-level feedback greatly helps the 4B agent | 40 → 55 and 57 of 60 | Significant |
| A trained critic is better than rules | 57 against 55 | **Not shown** |
| Reading the reasoning trace helps the critic | Macro-F1 0.76 against 0.75 | **Not shown** |
| Imitation turns a 0.6B model into a working agent | 0 → 10 of 20 | Clear, small sample |
| A small agent trained only on good moves does not use feedback | 93% repeated actions | Clear in one run; cause untested |

## 11. Limitations

- **One environment.** The labeller and rules are written for ALFWorld, whose mistakes are unusually easy to describe with rules.
- **Labels resemble rules,** which favours B1 offline and limits C1.
- **The labels await a human check.** A sample of 50 has been prepared but not yet judged.
- **Reused test games.** Twenty of the 60 test games were the pilot. Section 8.2 also reports the other 40.
- **Few repetitions.** Each live setup was run once, with one agent seed.
- **Seen rooms.** P1 has so far been tested only in rooms that also appear in training.
- **Possible hidden information.** We still need to confirm that C1's suggested actions never revealed the location of an unseen object.

## 12. Where we stand and what comes next

1. **Now:** finish retraining the 0.6B agent with corrections and compare it alone and with rules.
2. **If it uses feedback:** test reworded feedback, then add the trained critic and the generic warning.
3. **If it does not:** block a rejected action instead of explaining it.
4. **Reasoning:** train P2 and P1-matched to test P-H2.
5. **Final test:** run the chosen setups on the 60 unseen-room games against the 4B's 40, 55 and 57.
6. **Critic:** use more unseen-room games, and separate timing from content.
7. **Second benchmark:** [ProcWorld](https://aclanthology.org/2025.emnlp-main.635/) is the closest match, with multi-room homes, partial observation and a text mode, but we found no code link in the paper. [ScienceWorld](https://github.com/allenai/ScienceWorld) is the alternative that is available now.

---

## Appendix

### A. Training settings

| Setting | Critics | P1 | P1 with corrections |
|---|---|---|---|
| Base model | Qwen3-0.6B | Qwen3-0.6B | Qwen3-0.6B |
| Training examples | 8,121 | 2,758 | 4,775 |
| Passes over the data | about 1 | about 2 | about 2 |
| Iterations (2 examples each) | 4,000 | 2,760 | 4,776 |
| LoRA rank / scale / dropout | 16 / 2 / 0.05 | same | same |
| Learning rate | 1e-4 | same | same |
| Maximum length | 2,304 tokens | same | same |
| Checkpoint chosen by | Macro-F1 (B4: AUROC) | Validation loss | Validation loss |

All training used mlx-lm on the laptop. Players sample with the 4B's settings: temperature 0.6, top-p 0.95, top-k 20.

### B. Running time

| Work | Hours |
|---|---|
| Smoke test and pilot | 11.7 |
| 300 training games | 169.9 |
| Oracle test (36 runs) | 33.6 |
| 60 seen-room games | 35.1 |
| Critic training and scoring | 25.4 |
| 40 new unseen-room games, agent alone | 22.3 |
| Live tests: B4, C1, B1 | 35.5 |
| **Total up to the live test** | **about 333** |
| P1 training and its games | about 5 |

Labelling, crashed attempts and idle time are not included.

### C. Where to find things

| Topic | Code | Data (`runs/`, not in git) |
|---|---|---|
| Zero-shot agent | `src/run_alfworld.py` | `train-300`, `valid-seen-60`, `valid-unseen-60` |
| Labeller | `src/label_runs.py` | `labels` |
| Oracle test | `src/oracle_critic.py` | `oracle` |
| Rules (B1) | `src/rule_critic.py` | `critics/b1` |
| Critic data, scoring, server | `src/build_pairs.py`, `src/make_sft_data.py`, `src/score_critic.py`, `src/critic_server.py` | `pairs`, `sft`, `critics` |
| Live test | `src/run_live.py` | `live-*` |
| 0.6B players | `src/make_agent_sft.py`, `src/make_correction_sft.py`, `src/player_server.py` | `sft-agent`, `players`, `player-*` |

Decisions and their reasons are in [DECISIONS.md](DECISIONS.md), and the wider literature is in [LITERATURE.md](LITERATURE.md).

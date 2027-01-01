# Environment-Aware Causal Debugging for LLM Agents

**Working draft, 1 January 2027.** Saptarshi Sau and Ankit Roy, Department of Information Technology, Jadavpur University.

This draft follows the work in the order we did it. All results were computed from the saved run files. Statements marked *hypothesis* have not been tested.

**Contents:** [1 Summary](#1-summary) · [2 Problem](#2-problem-and-related-work) · [3 Environment and data](#3-environment-and-data) · [4 Zero-shot agent](#4-step-1-the-zero-shot-agent) · [5 Error taxonomy](#5-step-2-finding-and-naming-the-mistakes) · [6 Oracle test](#6-step-3-the-oracle-test) · [7 Trained critic](#7-step-4-training-a-critic) · [8 Live test and the sticking point](#8-step-5-the-live-test-and-where-we-got-stuck) · [9 Small model as main agent](#9-step-6-the-06b-model-as-the-main-agent) · [10 Findings](#10-what-we-have-found-so-far) · [11 Limitations](#11-limitations) · [12 Next steps](#12-where-we-stand-and-what-comes-next) · [Appendix](#appendix)

---

## 1. Summary

A language model agent that works over many steps can lose a whole task through one early mistake. We study whether such mistakes can be found at the step where they happen, named, and corrected before they are carried out.

1. We ran Qwen3-4B zero-shot on ALFWorld, a text-based household environment, and saved every observation, reasoning trace and action.
2. We built a program that replays each game and labels every step as correct or as one of six error types.
3. An oracle test on 12 fixable failures showed that specific feedback at the wrong step rescued 10, while asking the agent again rescued 1.
4. We fine-tuned Qwen3-0.6B as a critic. On 60 games in unseen rooms, it raised the 4B agent from 40 to 57 wins.
5. **Hand-written if-else rules reached 55 wins on the same games.** We therefore cannot claim that a trained critic is better than rules.
6. We then asked whether a 0.6B model can be the *main agent*. Trained only on the 4B's good moves, it played reasonably well but ignored feedback. We retrained it with correction examples, and trained a control on the same situations and answers without the feedback notes.
7. In a final test on 60 unseen-room games, with its comparisons fixed in advance, **the 0.6B agent trained with corrections won 53 alone and 56 with the rules**, against 28 with the rules for the agent trained only on good moves. Part of that gap comes from its extra training data: the control, which had the same data without the notes, won 48 alone and 49 with the rules.
8. **What the feedback notes teach is to respond to a checker.** Agents trained with them repeated 0.5–3% of rejected actions; the control repeated 90%. The notes were not shown to improve play without a checker (53 against the control's 48, p = 0.45 after correction), and removing the reason from the note made no significant difference to wins (56 against 55).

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

- **P-H1:** A fine-tuned 0.6B agent with feedback can match the 4B agent playing alone. *Supported on 60 unseen games (Section 9.7).*
- **P-H2:** Learning from the 4B's reasoning helps a small agent more than learning from actions alone. *Not tested yet.*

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

### 9.5 Teaching P1 to use feedback

We added **2,017 correction examples**. Each shows a situation, a wrong action, the checker's feedback and a correct action. The player never sees or writes the error codes.

| | E1 | E2 | E3 | E4 | E5 | E6 | Total |
|---|---|---|---|---|---|---|---|
| Corrections | 400 | 400 | 400 | 302 | 400 | 115 | 2,017 |

Of these, 1,098 come from the 4B's own mistakes, and 919 pair a good step with a wrong action that the rules would flag. The correct action never relies on hidden information. With the good moves, the new training set has 4,775 examples.

The new model, **P1-FB**, plays the same 20 games alone and with the rules. Before training we defined success as follows: it stops repeating rejected actions **and** wins more games with the rules than alone.

| Same 20 seen-room games | Alone | With rules | Alarms | Rejected action repeated |
|---|---|---|---|---|
| Qwen3-4B, zero-shot | 11 | not run | – | – |
| P1 | 10 | 9 | 306 | 285 (93%) |
| **P1-FB** | **16** | **18** | **47** | **1 (2%)** |

| Type | 4B | P1 | P1-FB | P1-FB with rules |
|---|---|---|---|---|
| Pick and place | 4/4 | 4/4 | 4/4 | 4/4 |
| Look under a lamp | 1/4 | 0/4 | 3/4 | 4/4 |
| Clean and place | 1/3 | 0/3 | 1/3 | 2/3 |
| Heat and place | 1/3 | 3/3 | 3/3 | 3/3 |
| Cool and place | 2/3 | 1/3 | 2/3 | 2/3 |
| Pick two and place | 2/3 | 2/3 | 3/3 | 3/3 |

| Comparison | Won only by the first | Won only by the second | p (exact McNemar) |
|---|---|---|---|
| P1-FB against P1, alone | 6 | 0 | 0.031 |
| P1-FB against P1, both with rules | 9 | 0 | 0.004 |
| P1-FB with rules against P1-FB alone | 2 | 0 | 0.50 |
| P1-FB alone against 4B alone | 6 | 1 | 0.13 |
| P1-FB with rules against 4B alone | 7 | 0 | 0.016 |

The p-values are not corrected for making five comparisons.

**What it shows.** P1-FB now changes its action when corrected, which supports the explanation in Section 9.4. The larger gain is in playing *without* feedback, from 10 to 16. The rules add two more games and harm none, but two games are too few to be significant. Both games still lost with the rules ended while the agent was searching for an object it had never seen, which error feedback cannot repair.

**What it does not show.** P1-FB had more training data than P1 (4,775 against 2,758 examples), and some corrections teach the planner's next action, a better teacher than the 4B. These 20 games therefore cannot say whether the gain comes from learning corrections, from more data or from better targets; Section 9.7 tests this with a control. Finally, seen-room games were used to develop these players.

### 9.6 Does it depend on the wording?

The rules in Section 9.5 used the same sentences as the training data, so P1-FB could have memorised them. We wrote new sentences that do not occur in the training data and replayed the same 20 games. For a loop, for example, "You have already done 'examine cd 1' 2 times with the same result" became "This was already tried 2 times and nothing new came of it".

| Wording | Won | Alarms | Rejected action repeated |
|---|---|---|---|
| Original | 18/20 | 47 | 1 |
| Feedback sentence reworded | 18/20 | 31 | 1 |
| Everything around it reworded too | 18/20 | 31 | 1 |

The same 18 games were won each time. **The response does not depend on our exact sentences.**

Because these games raise few alarms, we also asked for a single action in 147 situations from the other 40 seen-room games. Each has a known wrong action and a known correct one.

| Prompt | Correct action | Repeated the wrong action |
|---|---|---|
| No feedback | 120 (82%) | 8 |
| Original feedback | 123 (84%) | 0 |
| Feedback sentence reworded | 129 (88%) | 0 |
| All reworded | 126 (86%) | 0 |

Feedback stopped every repetition, in all three wordings. However, P1-FB already chose correctly in 82% of cases without it, so the message adds little here. In the 8 situations where it would have repeated the mistake, feedback always changed the action, but only 2 of the new actions were the known correct one. (Another reasonable action may exist, as we compare with a single answer.) This leaves a simpler explanation open: P1-FB may have learned "when a note appears, do something other than the quoted action" without using the *reason*. A note that gives no reason tests this in Section 9.7.

### 9.7 The final experiment: 120 games

**Design.** The results above rest on 20 games in seen rooms. We therefore fixed one larger experiment before running it: the players, the games, the settings and three main comparisons. We trained two more players.

| Player | Good moves | Corrected situations and answers | Feedback notes |
|---|---|---|---|
| P1 | Yes | – | – |
| P1-FB (seeds 0 and 1) | Yes | Yes | Yes |
| Control | Yes | Yes | **No** |

The control has the same 4,775 situations and answers as P1-FB. Only the note, which quotes the rejected action and gives the feedback, is removed. A seed is a separate training run on the same data with a different random start; it is not a checkpoint, which is a save made during one run. Every player played the 60 seen-room and the 60 unseen-room games. Seen-room games helped choose the checkpoints, so the conclusions rest on the unseen rooms.

**Results: games won, of 60**

| Player | Checker | Seen rooms | **Unseen rooms** | Rescued / harmed (unseen) | Rejected action repeated (unseen) |
|---|---|---|---|---|---|
| 4B, zero-shot | None | 34 | 40 | – | – |
| 4B, zero-shot | Rules | not run | 55 | 17 / 2 | 3 of 293 (1%) |
| P1 | None | 25 | 29 | – | – |
| P1 | Rules | 25 | 28 | 1 / 2 | 896 of 1,150 (78%) |
| **P1-FB, seed 0** | None | 46 | **53** | – | – |
| **P1-FB, seed 0** | Rules | 50 | **56** | 4 / 1 | 1 of 185 (0.5%) |
| P1-FB, seed 0 | Rules, no reason given | 49 | 55 | 3 / 1 | 66 of 275 (24%) |
| P1-FB, seed 0 | Generic warning (B4) | 46 | 52 | 0 / 1 | 15 of 109 (14%) |
| P1-FB, seed 0 | Trained critic (C2) | 53 | 55 | 2 / 0 | 3 of 144 (2%) |
| P1-FB, seed 1 | None | 37 | 46 | – | – |
| P1-FB, seed 1 | Rules | 49 | 53 | 7 / 0 | 6 of 211 (3%) |
| Control | None | 46 | 48 | – | – |
| Control | Rules | 47 | 49 | 1 / 0 | 328 of 364 (90%) |

We used C2 and not C1 because these players write no reasoning for C1 to read.

**Main comparisons, unseen rooms** (exact McNemar, Holm-corrected for three tests)

| Question | Comparison | Won | Won only by first / second | p | Corrected p |
|---|---|---|---|---|---|
| 1. With rules, does P1-FB beat P1? | P1-FB + rules against P1 + rules | 56 / 28 | 28 / 0 | < 0.0001 | **< 0.0001** |
| 2. Do the notes improve play alone? | P1-FB against control | 53 / 48 | 8 / 3 | 0.23 | 0.45 |
| 3. Does the reason matter for winning? | Reason against no reason | 56 / 55 | 2 / 1 | 1.0 | 1.0 |

**What it shows**

- **The advantage of P1-FB over P1 is large and holds in new rooms.** It should not be credited to the feedback notes alone, because P1-FB also had more training data.
- **Most of the gain in playing alone appears without the notes.** The control, which never saw a note, won 48 games against P1's 29, and in seen rooms it equalled P1-FB (46 each). The likely cause is the added situations and answers, some of them from the planner. We cannot separate the two.
- **The notes teach the agent to respond to a checker.** The control repeats nearly every rejected action, as P1 does. Both P1-FB seeds almost never do. This is the clearest effect of the notes.
- **Training luck is large.** The two P1-FB seeds differ by 9 games (seen) and 7 games (unseen) when playing alone, and the control falls between them in unseen rooms. With the rules they differ by only 1 and 3.

**What is suggestive only.** These comparisons were not among the three fixed in advance, and their p-values are uncorrected.

- With the rules, P1-FB beat the control 56 to 49 (8 / 1, p = 0.039). Seed 1 did not clearly do so (53 to 49, 6 / 2, p = 0.29).
- The rules clearly helped seed 1 (46 to 53, 7 / 0, p = 0.016) but not seed 0 (53 to 56, 4 / 1, p = 0.38), which had little left to gain.
- P1-FB alone beat the zero-shot 4B (53 to 40, 16 / 3, p = 0.004), at about 0.5 seconds per step against 68. The contest is unequal, because the 4B was not fine-tuned.
- Removing the reason raised the share of rejected actions repeated from 1 of 185 (0.5%) to 66 of 275 (24%), although wins barely changed (56 against 55). So the reason may affect behaviour without a shown effect on winning.
- The reason may still guide the second choice. With it, the rules also objected to the second choice in 88 of 185 alarms (48%); without it, in 204 of 275 (74%). The same rules judge both, and the games diverge after the first alarm, so this needs its own test.

**What failed.** B4 told us little here. It raised no alarms in the seen rooms and alarms in only 3 unseen-room games. Its threshold was set on the 4B's games and, as planned, was not changed.

## 10. What we have found so far

| Finding | Evidence | Strength |
|---|---|---|
| Feedback at the wrong step rescues games; asking again does not | Oracle test, 10 and 8 against 1 of 12 | Significant, small and selected sample |
| Typed, step-level feedback greatly helps the 4B agent | 40 → 55 and 57 of 60 | Significant |
| A trained critic is better than rules | 57 against 55 | **Not shown** |
| Reading the reasoning trace helps the critic | Macro-F1 0.76 against 0.75 | **Not shown** |
| Imitation turns a 0.6B model into a working agent | 0 → 10 of 20 (seen rooms); 29 of 60 in unseen rooms | Clear |
| A small agent trained without feedback notes does not use feedback | 78% (P1) and 90% (control) repeated, unseen rooms | Clear in two players |
| Feedback notes in training teach it to respond to a checker | 0.5% and 3% repeated, unseen rooms | Clear in two seeds; holds for new wording |
| More situations and answers make it a better agent on its own | P1 29, control 48, P1-FB 53 and 46 of 60 | Strong, but not one of the main comparisons |
| The feedback notes make it better on its own | 53 against 48; seed 1 won 46 | **Not shown** |
| The reason in the note helps it win | 56 against 55 | **Not shown** |
| The rules help the retrained agent further | 53 → 56 (seed 0), 46 → 53 (seed 1) | Suggestive |
| The trained critic is better than rules for the small agent | 55 against 56 | **Not shown** |

## 11. Limitations

- **One environment.** The labeller and rules are written for ALFWorld, whose mistakes are unusually easy to describe with rules.
- **Labels resemble rules,** which favours B1 offline and limits C1.
- **The labels await a human check.** A sample of 50 has been prepared but not yet judged.
- **Reused test games.** Twenty of the 60 test games were the pilot. Section 8.2 also reports the other 40.
- **Few repetitions.** Each setup was played once, with one agent seed. P1-FB was trained with two seeds, P1 and the control with one. The two P1-FB seeds differ by up to 9 games, so small gaps between players mean little.
- **Little room left.** At 53 to 56 wins of 60, the final test can only detect large differences. Comparisons 2 and 3 are "not shown", which does not mean "no effect".
- **Unequal training.** P1-FB and the control had more data than P1, and some of their answers come from the planner. The 4B was not fine-tuned.
- **The checker knows the goal.** The rules receive the target object and destination from the game's data, though not where hidden objects are.
- **Seen rooms were used for development.** They helped choose the 0.6B checkpoints. Of the first 20, three share both task and room with a training game.
- **Suggestions naming unseen objects.** We checked every suggested action against what the agent had been shown. In unseen rooms, 1 of C1's 56 named an object that had not appeared, and the guess was wrong (the object was not there). None of C2's 45 did.

## 12. Where we stand and what comes next

The ALFWorld experiment for the 0.6B agent is complete. We do not add games or change settings after seeing these results.

1. **Second benchmark** (to be decided): [ProcWorld](https://aclanthology.org/2025.emnlp-main.635/) is the closest match, with multi-room homes, partial observation and a text mode, but we found no code link in the paper. [ScienceWorld](https://github.com/allenai/ScienceWorld) is the alternative that is available now. It should leave more room for improvement than ALFWorld does.
2. **Reasoning:** train P2 and P1-matched to test P-H2. None of the players so far has learned from reasoning traces.
3. **Repetitions:** train more seeds of P1, P1-FB and the control, since training luck is large.
4. **Critic:** separate timing from content, and test where rules should fail.
5. **Human check** of the 50 sampled labels.

---

## Appendix

### A. Training settings

| Setting | Critics | P1 | P1-FB and control |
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
| Final experiment: training two players | 9.2 |
| Final experiment: 22 setups of 60 games | 5.7 |

Labelling, crashed attempts and idle time are not included.

### C. Where to find things

| Topic | Code | Data (`runs/`, not in git) |
|---|---|---|
| Zero-shot agent | `src/agent/run_alfworld.py` | `train-300`, `valid-seen-60`, `valid-unseen-60` |
| Labeller | `src/labelling/label_runs.py` | `labels` |
| Oracle test | `src/labelling/oracle_critic.py` | `oracle` |
| Rules (B1) | `src/critic/rule_critic.py` | `critics/b1` |
| Critic data, scoring, server | `src/critic/build_pairs.py`, `src/critic/make_sft_data.py`, `src/critic/score_critic.py`, `src/critic/critic_server.py` | `pairs`, `sft`, `critics` |
| Live test | `src/agent/run_live.py` | `live-*` |
| Final experiment | `src/final/run_final.sh`, `src/final/final_report.py` | `final` |
| 0.6B players | `src/player/make_agent_sft.py`, `src/player/make_correction_sft.py`, `src/agent/player_server.py`, `src/critic/reworded.py`, `src/player/probe_feedback.py` | `sft-agent`, `players`, `player-*` |

Decisions and their reasons are in [DECISIONS.md](DECISIONS.md), and the wider literature is in [LITERATURE.md](literature/LITERATURE.md).

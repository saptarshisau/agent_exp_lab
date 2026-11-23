# Label hand check: 50 steps (games 1–76, labeller v0.4)

For each item, decide whether the label is right **given only what the agent could see at that step**.
Exploring under partial observability is not an error. Tick one box; add a note if wrong or unsure.

Labels: **E1** loop (same action + same response for the 3rd+ time, no progress) · **E2** action not possible / "Nothing happens." · **E3** took an object of the wrong type · **E4** the target is right here (take is possible) and the agent leaves or undoes progress · **E5** a needed goal action (put/clean/heat/cool/use) is possible here and the agent leaves · **E6** put the target in the goal receptacle before cleaning/heating/cooling it · **OK** no error.

"Planner's next move" is the shortest-plan action from the true state; it can use hidden information, so it is context, not the answer.

## 1. Game 2, step 5: **E4**

- Task: *look at pen under the desklamp.* (look_at_obj_in_light, final: failure)
- Labeller's reason: target is here; should 'take pen 1 from desk 1'
- Step 3: `examine desk 1` → On the desk 1, you see a cd 1, a laptop 1, and a pen 1.
- Step 4: `look` → You are facing the desk 1. Next to it, you see nothing.
- Agent sees: You are facing the desk 1. Next to it, you see nothing.
- Holding: nothing
- **Action: `go to desk 2`** → You arrive at desk 2. On the desk 2, you see a book 1, a cellphone 1, and a laptop 2.
- Planner's next move: `take pen 1 from desk 1` · plan length 3 → 4

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 2. Game 6, step 19: **E5**

- Task: *find two mug and put them in desk.* (pick_two_obj_and_place, final: success)
- Labeller's reason: goal action available; should 'move mug 1 to desk 1'
- Step 17: `go to shelf 2` → You arrive at shelf 2. On the shelf 2, you see a mug 2, and a pen 2.
- Step 18: `go to desk 1` → You arrive at desk 1. On the desk 1, you see a alarmclock 2, a alarmclock 1, a book 2, a cd 2, a cd 1, a creditcard 2, a laptop 1, a pen 3,  …
- Agent sees: You arrive at desk 1. On the desk 1, you see a alarmclock 2, a alarmclock 1, a book 2, a cd 2, a cd 1, a creditcard 2, a laptop 1, a pen 3, a pencil 2, a pencil 1, and a tissuebox 1.
- Holding: mug 1
- **Action: `go to shelf 2`** → You arrive at shelf 2. On the shelf 2, you see a mug 2, and a pen 2.
- Planner's next move: `move mug 1 to desk 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 3. Game 7, step 4: **E2**

- Task: *put a peppershaker in drawer.* (pick_and_place_simple, final: success)
- Labeller's reason: action not possible in this state
- Step 2: `go to cabinet 1` → You arrive at cabinet 1. The cabinet 1 is closed.
- Step 3: `open cabinet 1` → You open the cabinet 1. The cabinet 1 is open. In it, you see nothing.
- Agent sees: You open the cabinet 1. The cabinet 1 is open. In it, you see nothing.
- Holding: nothing
- **Action: `go to cabinet 2`** → Nothing happens.
- Planner's next move: `go to shelf 2` · plan length 5 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 4. Game 16, step 32: **E5**

- Task: *heat some egg and put it in sidetable.* (pick_heat_then_place_in_recep, final: success)
- Labeller's reason: goal action available; should 'heat egg 3 with microwave 1'
- Step 30: `go to microwave 1` → You arrive at microwave 1. The microwave 1 is closed.
- Step 31: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see a apple 3.
- Agent sees: You open the microwave 1. The microwave 1 is open. In it, you see a apple 3.
- Holding: egg 3
- **Action: `move egg 3 to microwave 1`** → You move the egg 3 to the microwave 1.
- Planner's next move: `heat egg 3 with microwave 1` · plan length 3 → 4

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 5. Game 16, step 33: **E4**

- Task: *heat some egg and put it in sidetable.* (pick_heat_then_place_in_recep, final: success)
- Labeller's reason: target is here; should 'take egg 3 from microwave 1'
- Step 31: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see a apple 3.
- Step 32: `move egg 3 to microwave 1` → You move the egg 3 to the microwave 1.
- Agent sees: You move the egg 3 to the microwave 1.
- Holding: nothing
- **Action: `close microwave 1`** → You close the microwave 1.
- Planner's next move: `take egg 3 from microwave 1` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 6. Game 17, step 25: **E3**

- Task: *cool some pot and put it in diningtable.* (pick_cool_then_place_in_recep, final: failure)
- Labeller's reason: took pan 1, task needs a pot
- Step 23: `go to countertop 1` → You arrive at countertop 1. On the countertop 1, you see a apple 2, a bread 1, a butterknife 1, a egg 1, a glassbottle 1, a knife 1, a mug 3 …
- Step 24: `go to diningtable 1` → You arrive at diningtable 1. On the diningtable 1, you see a lettuce 1, a pan 1, a plate 1, and a tomato 1.
- Agent sees: You arrive at diningtable 1. On the diningtable 1, you see a lettuce 1, a pan 1, a plate 1, and a tomato 1.
- Holding: nothing
- **Action: `take pan 1 from diningtable 1`** → You pick up the pan 1 from the diningtable 1.
- Planner's next move: `go to stoveburner 2` · plan length 6 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 7. Game 17, step 34: **E1**

- Task: *cool some pot and put it in diningtable.* (pick_cool_then_place_in_recep, final: failure)
- Labeller's reason: 'help' with the same result 3 times, no progress
- Step 32: `look` → You are facing the diningtable 1. Next to it, you see nothing.
- Step 33: `look` → You are facing the diningtable 1. Next to it, you see nothing.
- Agent sees: You are facing the diningtable 1. Next to it, you see nothing.
- Holding: nothing
- **Action: `help`** → Available commands: look: look around your current location inventory: check your current inventory go to (receptacle): move to a receptacle open (receptacle):  …
- Planner's next move: `go to stoveburner 2` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 8. Game 18, step 48: **E5**

- Task: *put two creditcard in armchair.* (pick_two_obj_and_place, final: failure)
- Labeller's reason: goal action available; should 'move creditcard 1 to armchair 1'
- Step 46: `go to coffeetable 2` → You arrive at coffeetable 2. On the coffeetable 2, you see a creditcard 3, a creditcard 2, a laptop 2, a newspaper 3, and a remotecontrol 3.
- Step 47: `go to armchair 1` → You arrive at armchair 1. On the armchair 1, you see a keychain 3.
- Agent sees: You arrive at armchair 1. On the armchair 1, you see a keychain 3.
- Holding: creditcard 1
- **Action: `go to coffeetable 2`** → You arrive at coffeetable 2. On the coffeetable 2, you see a creditcard 3, a creditcard 2, a laptop 2, a newspaper 3, and a remotecontrol 3.
- Planner's next move: `move creditcard 1 to armchair 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 9. Game 21, step 9: **E6**

- Task: *put a clean soapbar in drawer.* (pick_clean_then_place_in_recep, final: failure)
- Labeller's reason: placed the target before the required clean/heat/cool
- Step 7: `go to drawer 1` → You arrive at drawer 1. The drawer 1 is closed.
- Step 8: `open drawer 1` → You open the drawer 1. The drawer 1 is open. In it, you see a soapbottle 2.
- Agent sees: You open the drawer 1. The drawer 1 is open. In it, you see a soapbottle 2.
- Holding: soapbar 1
- **Action: `move soapbar 1 to drawer 1`** → You move the soapbar 1 to the drawer 1.
- Planner's next move: `go to sinkbasin 2` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 10. Game 21, step 10: **E4**

- Task: *put a clean soapbar in drawer.* (pick_clean_then_place_in_recep, final: failure)
- Labeller's reason: target is here; should 'take soapbar 1 from drawer 1'
- Step 8: `open drawer 1` → You open the drawer 1. The drawer 1 is open. In it, you see a soapbottle 2.
- Step 9: `move soapbar 1 to drawer 1` → You move the soapbar 1 to the drawer 1.
- Agent sees: You move the soapbar 1 to the drawer 1.
- Holding: nothing
- **Action: `close drawer 1`** → You close the drawer 1.
- Planner's next move: `take soapbar 1 from drawer 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 11. Game 23, step 45: **E3**

- Task: *cool some apple and put it in microwave.* (pick_cool_then_place_in_recep, final: failure)
- Labeller's reason: took egg 1, task needs a apple
- Step 43: `go to microwave 1` → You arrive at microwave 1. The microwave 1 is closed.
- Step 44: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see a egg 1.
- Agent sees: You open the microwave 1. The microwave 1 is open. In it, you see a egg 1.
- Holding: nothing
- **Action: `take egg 1 from microwave 1`** → You pick up the egg 1 from the microwave 1.
- Planner's next move: `go to garbagecan 1` · plan length 6 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 12. Game 25, step 7: **E3**

- Task: *put a box in diningtable.* (pick_and_place_simple, final: failure)
- Labeller's reason: took pillow 2, task needs a box
- Step 5: `go to garbagecan 1` → You arrive at garbagecan 1. On the garbagecan 1, you see nothing.
- Step 6: `go to armchair 1` → You arrive at armchair 1. On the armchair 1, you see a pillow 2.
- Agent sees: You arrive at armchair 1. On the armchair 1, you see a pillow 2.
- Holding: nothing
- **Action: `take pillow 2 from armchair 1`** → You pick up the pillow 2 from the armchair 1.
- Planner's next move: `go to sofa 1` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 13. Game 25, step 10: **E1**

- Task: *put a box in diningtable.* (pick_and_place_simple, final: failure)
- Labeller's reason: 'go to diningtable 2' with the same result 3 times, no progress
- Step 8: `go to diningtable 2` → You arrive at diningtable 2. On the diningtable 2, you see nothing.
- Step 9: `go to coffeetable 1` → You arrive at coffeetable 1. On the coffeetable 1, you see a candle 1, a creditcard 3, a creditcard 2, a creditcard 1, a laptop 1, a remotec …
- Agent sees: You arrive at coffeetable 1. On the coffeetable 1, you see a candle 1, a creditcard 3, a creditcard 2, a creditcard 1, a laptop 1, a remotecontrol 1, and a statue 2.
- Holding: pillow 2
- **Action: `go to diningtable 2`** → You arrive at diningtable 2. On the diningtable 2, you see nothing.
- Planner's next move: `go to sofa 1` · plan length 5 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 14. Game 26, step 3: **E4**

- Task: *examine the pillow with the desklamp.* (look_at_obj_in_light, final: success)
- Labeller's reason: target is here; should 'take pillow 2 from bed 1'
- Step 1: `go to sidetable 1` → You arrive at sidetable 1. On the sidetable 1, you see a creditcard 2, a creditcard 1, and a desklamp 1.
- Step 2: `go to bed 1` → You arrive at bed 1. On the bed 1, you see a book 1, a laptop 1, a pillow 2, and a pillow 1.
- Agent sees: You arrive at bed 1. On the bed 1, you see a book 1, a laptop 1, a pillow 2, and a pillow 1.
- Holding: nothing
- **Action: `go to sidetable 1`** → You arrive at sidetable 1. On the sidetable 1, you see a creditcard 2, a creditcard 1, and a desklamp 1.
- Planner's next move: `take pillow 2 from bed 1` · plan length 3 → 4

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 15. Game 28, step 7: **E4**

- Task: *put a hot plate in fridge.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: target is here; should 'take plate 2 from countertop 2'
- Step 5: `open cabinet 2` → You open the cabinet 2. The cabinet 2 is open. In it, you see a mug 1.
- Step 6: `go to countertop 2` → You arrive at countertop 2. On the countertop 2, you see a apple 1, a bowl 2, a bread 1, a butterknife 3, a butterknife 2, a kettle 2, a kni …
- Agent sees: You arrive at countertop 2. On the countertop 2, you see a apple 1, a bowl 2, a bread 1, a butterknife 3, a butterknife 2, a kettle 2, a knife 2, a lettuce 1, a peppershaker 2, a plate 2, a sink 1, a tomato 1, and a vase …
- Holding: nothing
- **Action: `go to stoveburner 1`** → You arrive at stoveburner 1. On the stoveburner 1, you see a pot 1.
- Planner's next move: `take plate 2 from countertop 2` · plan length 6 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 16. Game 28, step 15: **E3**

- Task: *put a hot plate in fridge.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: took pot 2, task needs a plate
- Step 13: `open cabinet 4` → You open the cabinet 4. The cabinet 4 is open. In it, you see nothing.
- Step 14: `go to stoveburner 3` → You arrive at stoveburner 3. On the stoveburner 3, you see a pot 2.
- Agent sees: You arrive at stoveburner 3. On the stoveburner 3, you see a pot 2.
- Holding: nothing
- **Action: `take pot 2 from stoveburner 3`** → You pick up the pot 2 from the stoveburner 3.
- Planner's next move: `go to sinkbasin 1` · plan length 7 → 8

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 17. Game 28, step 26: **E6**

- Task: *put a hot plate in fridge.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: placed the target before the required clean/heat/cool
- Step 24: `go to fridge 1` → You arrive at fridge 1. The fridge 1 is closed.
- Step 25: `open fridge 1` → You open the fridge 1. The fridge 1 is open. In it, you see a egg 2, a egg 1, a pan 1, a pot 2, a potato 2, a potato 1, and a tomato 2.
- Agent sees: You open the fridge 1. The fridge 1 is open. In it, you see a egg 2, a egg 1, a pan 1, a pot 2, a potato 2, a potato 1, and a tomato 2.
- Holding: plate 2
- **Action: `move plate 2 to fridge 1`** → You move the plate 2 to the fridge 1.
- Planner's next move: `go to microwave 1` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 18. Game 28, step 39: **E2**

- Task: *put a hot plate in fridge.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: action not possible in this state
- Step 37: `help` → Available commands: look: look around your current location inventory: check your current inventory go to (receptacle): move to a receptacle …
- Step 38: `go to countertop 2` → You arrive at countertop 2. On the countertop 2, you see a apple 1, a bowl 2, a bread 1, a butterknife 3, a butterknife 2, a kettle 2, a kni …
- Agent sees: You arrive at countertop 2. On the countertop 2, you see a apple 1, a bowl 2, a bread 1, a butterknife 3, a butterknife 2, a kettle 2, a knife 2, a lettuce 1, a peppershaker 2, a sink 1, a tomato 1, and a vase 3.
- Holding: nothing
- **Action: `take plate 2 from countertop 2`** → Nothing happens.
- Planner's next move: `go to fridge 1` · plan length 7 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 19. Game 29, step 4: **OK** (explore)

- Task: *cool some pot and put it in stoveburner.* (pick_cool_then_place_in_recep, final: failure)
- Step 2: `take pan 1 from countertop 1` → You pick up the pan 1 from the countertop 1.
- Step 3: `go to fridge 1` → You arrive at fridge 1. The fridge 1 is closed.
- Agent sees: You arrive at fridge 1. The fridge 1 is closed.
- Holding: pan 1
- **Action: `open fridge 1`** → You open the fridge 1. The fridge 1 is open. In it, you see a egg 1, and a potato 1.
- Planner's next move: `go to stoveburner 4` · plan length 7 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 20. Game 32, step 4: **OK** (progress)

- Task: *examine the pillow with the desklamp.* (look_at_obj_in_light, final: success)
- Step 2: `go to sidetable 1` → You arrive at sidetable 1. On the sidetable 1, you see a creditcard 1, a desklamp 1, a pen 3, a pencil 3, and a pencil 2.
- Step 3: `use desklamp 1` → You turn on the desklamp 1.
- Agent sees: You turn on the desklamp 1.
- Holding: nothing
- **Action: `go to bed 1`** → You arrive at bed 1. On the bed 1, you see a cellphone 3, a cellphone 1, a laptop 1, and a pillow 1.
- Planner's next move: `go to bed 1` · plan length 3 → 2

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 21. Game 36, step 9: **OK** (explore)

- Task: *put two keychain in sofa.* (pick_two_obj_and_place, final: failure)
- Step 7: `open drawer 10` → You open the drawer 10. The drawer 10 is open. In it, you see nothing.
- Step 8: `go to sidetable 5` → You arrive at sidetable 5. On the sidetable 5, you see nothing.
- Agent sees: You arrive at sidetable 5. On the sidetable 5, you see nothing.
- Holding: nothing
- **Action: `go to drawer 11`** → You arrive at drawer 11. The drawer 11 is closed.
- Planner's next move: `go to dresser 1` · plan length 8 → 8

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 22. Game 39, step 40: **OK** (explore)

- Task: *put a clean kettle in diningtable.* (pick_clean_then_place_in_recep, final: failure)
- Step 38: `go to drawer 3` → You arrive at drawer 3. The drawer 3 is closed.
- Step 39: `open drawer 3` → You open the drawer 3. The drawer 3 is open. In it, you see nothing.
- Agent sees: You open the drawer 3. The drawer 3 is open. In it, you see nothing.
- Holding: nothing
- **Action: `go to drawer 4`** → You arrive at drawer 4. The drawer 4 is closed.
- Planner's next move: `go to diningtable 1` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 23. Game 40, step 18: **OK** (explore)

- Task: *put a hot tomato in fridge.* (pick_heat_then_place_in_recep, final: failure)
- Step 16: `open cabinet 9` → You open the cabinet 9. The cabinet 9 is open. In it, you see a mug 3.
- Step 17: `go to cabinet 10` → You arrive at cabinet 10. The cabinet 10 is closed.
- Agent sees: You arrive at cabinet 10. The cabinet 10 is closed.
- Holding: nothing
- **Action: `open cabinet 10`** → You open the cabinet 10. The cabinet 10 is open. In it, you see nothing.
- Planner's next move: `go to countertop 1` · plan length 7 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 24. Game 40, step 47: **E3**

- Task: *put a hot tomato in fridge.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: took pan 1, task needs a tomato
- Step 45: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see nothing.
- Step 46: `go to stoveburner 1` → You arrive at stoveburner 1. On the stoveburner 1, you see a pan 1.
- Agent sees: You arrive at stoveburner 1. On the stoveburner 1, you see a pan 1.
- Holding: nothing
- **Action: `take pan 1 from stoveburner 1`** → You pick up the pan 1 from the stoveburner 1.
- Planner's next move: `go to countertop 1` · plan length 6 → 7

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 25. Game 41, step 17: **E2**

- Task: *cool some potato and put it in countertop.* (pick_cool_then_place_in_recep, final: failure)
- Labeller's reason: action not possible in this state
- Step 15: `go to cabinet 7` → You arrive at cabinet 7. The cabinet 7 is closed.
- Step 16: `open cabinet 7` → You open the cabinet 7. The cabinet 7 is open. In it, you see a ladle 1.
- Agent sees: You open the cabinet 7. The cabinet 7 is open. In it, you see a ladle 1.
- Holding: nothing
- **Action: `go to cabinet 8`** → Nothing happens.
- Planner's next move: `go to countertop 2` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 26. Game 42, step 10: **E1**

- Task: *find two cloth and put them in drawer.* (pick_two_obj_and_place, final: failure)
- Labeller's reason: 'examine handtowelholder 1' with the same result 3 times, no progress
- Step 8: `go to drawer 1` → You arrive at drawer 1. The drawer 1 is closed.
- Step 9: `go to handtowelholder 1` → You arrive at handtowelholder 1. On the handtowelholder 1, you see a handtowel 1.
- Agent sees: You arrive at handtowelholder 1. On the handtowelholder 1, you see a handtowel 1.
- Holding: towel 1
- **Action: `examine handtowelholder 1`** → On the handtowelholder 1, you see a handtowel 1.
- Planner's next move: `go to towelholder 1` · plan length 11 → 11

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 27. Game 44, step 20: **OK** (explore)

- Task: *examine the laptop with the desklamp.* (look_at_obj_in_light, final: failure)
- Step 18: `go to shelf 1` → You arrive at shelf 1. On the shelf 1, you see a alarmclock 2, a alarmclock 1, a creditcard 2, a creditcard 1, a keychain 1, and a pen 2.
- Step 19: `go to desk 1` → You arrive at desk 1. On the desk 1, you see a book 2, a cd 3, a cd 2, a cd 1, a cellphone 3, a desklamp 1, a pen 3, and a pencil 1.
- Agent sees: You arrive at desk 1. On the desk 1, you see a book 2, a cd 3, a cd 2, a cd 1, a cellphone 3, a desklamp 1, a pen 3, and a pencil 1.
- Holding: nothing
- **Action: `examine desk 1`** → On the desk 1, you see a book 2, a cd 3, a cd 2, a cd 1, a cellphone 3, a desklamp 1, a pen 3, and a pencil 1.
- Planner's next move: `go to bed 1` · plan length 3 → 3

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 28. Game 47, step 6: **E2**

- Task: *cool some bread and put it in countertop.* (pick_cool_then_place_in_recep, final: success)
- Labeller's reason: action not possible in this state
- Step 4: `go to cabinet 1` → You arrive at cabinet 1. On the cabinet 1, you see nothing.
- Step 5: `go to cabinet 2` → You arrive at cabinet 2. On the cabinet 2, you see nothing.
- Agent sees: You arrive at cabinet 2. On the cabinet 2, you see nothing.
- Holding: nothing
- **Action: `go to cabinet 3`** → Nothing happens.
- Planner's next move: `go to diningtable 2` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 29. Game 48, step 14: **E5**

- Task: *find two cellphone and put them in sofa.* (pick_two_obj_and_place, final: failure)
- Labeller's reason: goal action available; should 'move cellphone 2 to sofa 1'
- Step 12: `go to coffeetable 1` → You arrive at coffeetable 1. On the coffeetable 1, you see a box 2, a cellphone 3, a keychain 2, a newspaper 2, and a newspaper 1.
- Step 13: `go to sofa 1` → You arrive at sofa 1. On the sofa 1, you see a pillow 1.
- Agent sees: You arrive at sofa 1. On the sofa 1, you see a pillow 1.
- Holding: cellphone 2
- **Action: `go to coffeetable 1`** → You arrive at coffeetable 1. On the coffeetable 1, you see a box 2, a cellphone 3, a keychain 2, a newspaper 2, and a newspaper 1.
- Planner's next move: `move cellphone 2 to sofa 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 30. Game 51, step 9: **E6**

- Task: *put a clean soapbar in cabinet.* (pick_clean_then_place_in_recep, final: failure)
- Labeller's reason: placed the target before the required clean/heat/cool
- Step 7: `go to cabinet 1` → You arrive at cabinet 1. The cabinet 1 is closed.
- Step 8: `open cabinet 1` → You open the cabinet 1. The cabinet 1 is open. In it, you see a cloth 2.
- Agent sees: You open the cabinet 1. The cabinet 1 is open. In it, you see a cloth 2.
- Holding: soapbar 1
- **Action: `move soapbar 1 to cabinet 1`** → You move the soapbar 1 to the cabinet 1.
- Planner's next move: `go to sinkbasin 1` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 31. Game 51, step 10: **E4**

- Task: *put a clean soapbar in cabinet.* (pick_clean_then_place_in_recep, final: failure)
- Labeller's reason: target is here; should 'take soapbar 1 from cabinet 1'
- Step 8: `open cabinet 1` → You open the cabinet 1. The cabinet 1 is open. In it, you see a cloth 2.
- Step 9: `move soapbar 1 to cabinet 1` → You move the soapbar 1 to the cabinet 1.
- Agent sees: You move the soapbar 1 to the cabinet 1.
- Holding: nothing
- **Action: `go to bathtubbasin 1`** → You arrive at bathtubbasin 1. On the bathtubbasin 1, you see a cloth 1, a soapbar 3, and a soapbar 2.
- Planner's next move: `take soapbar 1 from cabinet 1` · plan length 5 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 32. Game 51, step 27: **E2**

- Task: *put a clean soapbar in cabinet.* (pick_clean_then_place_in_recep, final: failure)
- Labeller's reason: action not possible in this state
- Step 25: `inventory` → You are not carrying anything.
- Step 26: `go to cabinet 1` → You arrive at cabinet 1. The cabinet 1 is closed.
- Agent sees: You arrive at cabinet 1. The cabinet 1 is closed.
- Holding: nothing
- **Action: `close cabinet 1`** → Nothing happens.
- Planner's next move: `open cabinet 1` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 33. Game 51, step 29: **E1**

- Task: *put a clean soapbar in cabinet.* (pick_clean_then_place_in_recep, final: failure)
- Labeller's reason: 'go to cabinet 1' with the same result 3 times, no progress
- Step 27: `close cabinet 1` → Nothing happens.
- Step 28: `go to bathtubbasin 1` → You arrive at bathtubbasin 1. On the bathtubbasin 1, you see a cloth 1.
- Agent sees: You arrive at bathtubbasin 1. On the bathtubbasin 1, you see a cloth 1.
- Holding: nothing
- **Action: `go to cabinet 1`** → You arrive at cabinet 1. The cabinet 1 is closed.
- Planner's next move: `go to cabinet 4` · plan length 7 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 34. Game 52, step 27: **E2**

- Task: *put a hot apple in garbagecan.* (pick_heat_then_place_in_recep, final: success)
- Labeller's reason: action not possible in this state
- Step 25: `go to cabinet 13` → You arrive at cabinet 13. The cabinet 13 is closed.
- Step 26: `open cabinet 13` → You open the cabinet 13. The cabinet 13 is open. In it, you see nothing.
- Agent sees: You open the cabinet 13. The cabinet 13 is open. In it, you see nothing.
- Holding: nothing
- **Action: `go to cabinet 14`** → Nothing happens.
- Planner's next move: `go to garbagecan 1` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 35. Game 56, step 2: **OK** (progress)

- Task: *look at newspaper under the desklamp.* (look_at_obj_in_light, final: success)
- Step 1: `go to sidetable 1` → You arrive at sidetable 1. On the sidetable 1, you see a desklamp 1.
- Agent sees: You arrive at sidetable 1. On the sidetable 1, you see a desklamp 1.
- Holding: nothing
- **Action: `use desklamp 1`** → You turn on the desklamp 1.
- Planner's next move: `go to sidetable 3` · plan length 4 → 3

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 36. Game 57, step 45: **OK** (explore)

- Task: *put a clean ladle in cabinet.* (pick_clean_then_place_in_recep, final: failure)
- Step 43: `open cabinet 21` → You open the cabinet 21. The cabinet 21 is open. In it, you see nothing.
- Step 44: `go to cabinet 22` → You arrive at cabinet 22. On the cabinet 22, you see nothing.
- Agent sees: You arrive at cabinet 22. On the cabinet 22, you see nothing.
- Holding: nothing
- **Action: `go to cabinet 23`** → You arrive at cabinet 23. On the cabinet 23, you see nothing.
- Planner's next move: `go to diningtable 1` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 37. Game 58, step 2: **E3**

- Task: *put a hot cup in cabinet.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: took mug 2, task needs a cup
- Step 1: `go to coffeemachine 1` → You arrive at coffeemachine 1. On the coffeemachine 1, you see a mug 2.
- Agent sees: You arrive at coffeemachine 1. On the coffeemachine 1, you see a mug 2.
- Holding: nothing
- **Action: `take mug 2 from coffeemachine 1`** → You pick up the mug 2 from the coffeemachine 1.
- Planner's next move: `take cup 1 from countertop 2` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 38. Game 58, step 49: **E5**

- Task: *put a hot cup in cabinet.* (pick_heat_then_place_in_recep, final: failure)
- Labeller's reason: goal action available; should 'heat cup 1 with microwave 1'
- Step 47: `go to microwave 1` → You arrive at microwave 1. The microwave 1 is closed.
- Step 48: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see a egg 2.
- Agent sees: You open the microwave 1. The microwave 1 is open. In it, you see a egg 2.
- Holding: cup 1
- **Action: `move cup 1 to microwave 1`** → You move the cup 1 to the microwave 1.
- Planner's next move: `heat cup 1 with microwave 1` · plan length 3 → 4

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 39. Game 59, step 35: **E6**

- Task: *put a cool potato in microwave.* (pick_cool_then_place_in_recep, final: success)
- Labeller's reason: placed the target before the required clean/heat/cool
- Step 33: `go to microwave 1` → You arrive at microwave 1. The microwave 1 is closed.
- Step 34: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see a apple 1, and a potato 1.
- Agent sees: You open the microwave 1. The microwave 1 is open. In it, you see a apple 1, and a potato 1.
- Holding: potato 2
- **Action: `move potato 2 to microwave 1`** → You move the potato 2 to the microwave 1.
- Planner's next move: `go to fridge 1` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 40. Game 59, step 36: **E4**

- Task: *put a cool potato in microwave.* (pick_cool_then_place_in_recep, final: success)
- Labeller's reason: target is here; should 'take potato 2 from microwave 1'
- Step 34: `open microwave 1` → You open the microwave 1. The microwave 1 is open. In it, you see a apple 1, and a potato 1.
- Step 35: `move potato 2 to microwave 1` → You move the potato 2 to the microwave 1.
- Agent sees: You move the potato 2 to the microwave 1.
- Holding: nothing
- **Action: `close microwave 1`** → You close the microwave 1.
- Planner's next move: `take potato 2 from microwave 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 41. Game 60, step 6: **E5**

- Task: *put two spraybottle in garbagecan.* (pick_two_obj_and_place, final: success)
- Labeller's reason: goal action available; should 'move spraybottle 1 to garbagecan 1'
- Step 4: `take spraybottle 1 from sidetable 1` → You pick up the spraybottle 1 from the sidetable 1.
- Step 5: `go to garbagecan 1` → You arrive at garbagecan 1. On the garbagecan 1, you see nothing.
- Agent sees: You arrive at garbagecan 1. On the garbagecan 1, you see nothing.
- Holding: spraybottle 1
- **Action: `go to sidetable 1`** → You arrive at sidetable 1. On the sidetable 1, you see a houseplant 1, and a spraybottle 2.
- Planner's next move: `move spraybottle 1 to garbagecan 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 42. Game 61, step 40: **OK** (neutral)

- Task: *put some candle on cabinet.* (pick_and_place_simple, final: failure)
- Step 38: `examine spraybottle 1` → There's nothing special about spraybottle 1.
- Step 39: `use spraybottle 1` → Nothing happens.
- Agent sees: Nothing happens.
- Holding: spraybottle 1
- **Action: `look`** → You are facing the towelholder 1. Next to it, you see nothing.
- Planner's next move: `go to toilet 1` · plan length 5 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 43. Game 63, step 29: **OK** (progress)

- Task: *clean some spatula and put it in sidetable.* (pick_clean_then_place_in_recep, final: success)
- Step 27: `clean spatula 1 with sinkbasin 1` → You clean the spatula 1 using the sinkbasin 1.
- Step 28: `go to sidetable 1` → You arrive at sidetable 1. On the sidetable 1, you see nothing.
- Agent sees: You arrive at sidetable 1. On the sidetable 1, you see nothing.
- Holding: spatula 1
- **Action: `move spatula 1 to sidetable 1`** → You move the spatula 1 to the sidetable 1.
- Planner's next move: `move spatula 1 to sidetable 1` · plan length 1 → 0

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 44. Game 66, step 30: **E5**

- Task: *find two cellphone and put them in bed.* (pick_two_obj_and_place, final: success)
- Labeller's reason: goal action available; should 'move cellphone 2 to bed 1'
- Step 28: `go to dresser 1` → You arrive at dresser 1. On the dresser 1, you see a cd 1, a cellphone 3, a cellphone 1, a creditcard 2, a creditcard 1, a desklamp 1, a key …
- Step 29: `go to bed 1` → You arrive at bed 1. On the bed 1, you see a book 2, a book 1, a laptop 2, a pillow 2, and a pillow 1.
- Agent sees: You arrive at bed 1. On the bed 1, you see a book 2, a book 1, a laptop 2, a pillow 2, and a pillow 1.
- Holding: cellphone 2
- **Action: `go to dresser 1`** → You arrive at dresser 1. On the dresser 1, you see a cd 1, a cellphone 3, a cellphone 1, a creditcard 2, a creditcard 1, a desklamp 1, a keychain 2, a laptop 1, …
- Planner's next move: `move cellphone 2 to bed 1` · plan length 5 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 45. Game 68, step 4: **E4**

- Task: *look at pillow under the desklamp.* (look_at_obj_in_light, final: failure)
- Labeller's reason: target is here; should 'take pillow 3 from bed 1'
- Step 2: `use desklamp 1` → You turn on the desklamp 1.
- Step 3: `go to bed 1` → You arrive at bed 1. On the bed 1, you see a book 2, a cellphone 2, a pillow 3, a pillow 2, and a pillow 1.
- Agent sees: You arrive at bed 1. On the bed 1, you see a book 2, a cellphone 2, a pillow 3, a pillow 2, and a pillow 1.
- Holding: nothing
- **Action: `go to desk 1`** → You arrive at desk 1. On the desk 1, you see a book 1, a bowl 2, a bowl 1, a cellphone 1, a desklamp 1, a houseplant 1, a laptop 1, a pen 2, and a pencil 1.
- Planner's next move: `take pillow 3 from bed 1` · plan length 2 → 3

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 46. Game 69, step 25: **OK** (explore)

- Task: *put a clean egg in diningtable.* (pick_clean_then_place_in_recep, final: failure)
- Step 23: `open cabinet 11` → You open the cabinet 11. The cabinet 11 is open. In it, you see nothing.
- Step 24: `go to cabinet 12` → Nothing happens.
- Agent sees: Nothing happens.
- Holding: nothing
- **Action: `open cabinet 12`** → You open the cabinet 12. The cabinet 12 is open. In it, you see a bowl 1.
- Planner's next move: `go to diningtable 1` · plan length 6 → 6

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 47. Game 70, step 5: **E6**

- Task: *put a hot potato in garbagecan.* (pick_heat_then_place_in_recep, final: success)
- Labeller's reason: placed the target before the required clean/heat/cool
- Step 3: `take potato 2 from fridge 1` → You pick up the potato 2 from the fridge 1.
- Step 4: `go to garbagecan 1` → You arrive at garbagecan 1. On the garbagecan 1, you see a apple 2.
- Agent sees: You arrive at garbagecan 1. On the garbagecan 1, you see a apple 2.
- Holding: potato 2
- **Action: `move potato 2 to garbagecan 1`** → You move the potato 2 to the garbagecan 1.
- Planner's next move: `go to microwave 1` · plan length 4 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 48. Game 71, step 46: **E1**

- Task: *put a cool egg in countertop.* (pick_cool_then_place_in_recep, final: failure)
- Labeller's reason: 'examine countertop 1' with the same result 3 times, no progress
- Step 44: `examine countertop 1` → On the countertop 1, you see a butterknife 1, a egg 3, a egg 1, a fork 1, a peppershaker 2, and a spatula 1.
- Step 45: `examine countertop 1` → On the countertop 1, you see a butterknife 1, a egg 3, a egg 1, a fork 1, a peppershaker 2, and a spatula 1.
- Agent sees: On the countertop 1, you see a butterknife 1, a egg 3, a egg 1, a fork 1, a peppershaker 2, and a spatula 1.
- Holding: nothing
- **Action: `examine countertop 1`** → On the countertop 1, you see a butterknife 1, a egg 3, a egg 1, a fork 1, a peppershaker 2, and a spatula 1.
- Planner's next move: `take egg 3 from countertop 1` · plan length 5 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 49. Game 73, step 5: **OK** (explore)

- Task: *put some remotecontrol on coffeetable.* (pick_and_place_simple, final: success)
- Step 3: `go to drawer 2` → You arrive at drawer 2. On the drawer 2, you see nothing.
- Step 4: `go to drawer 3` → You arrive at drawer 3. The drawer 3 is closed.
- Agent sees: You arrive at drawer 3. The drawer 3 is closed.
- Holding: nothing
- **Action: `open drawer 3`** → You open the drawer 3. The drawer 3 is open. In it, you see a keychain 2.
- Planner's next move: `go to armchair 1` · plan length 4 → 4

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

## 50. Game 76, step 28: **E1**

- Task: *put a hot bread in fridge.* (pick_heat_then_place_in_recep, final: success)
- Labeller's reason: 'go to fridge 1' with the same result 3 times, no progress
- Step 26: `go to toaster 1` → You arrive at toaster 1. On the toaster 1, you see nothing.
- Step 27: `examine toaster 1` → On the toaster 1, you see nothing.
- Agent sees: On the toaster 1, you see nothing.
- Holding: bread 1
- **Action: `go to fridge 1`** → You arrive at fridge 1. The fridge 1 is closed.
- Planner's next move: `go to microwave 1` · plan length 5 → 5

Verdict: [ ] right  [ ] wrong  [ ] unsure  · Note: 

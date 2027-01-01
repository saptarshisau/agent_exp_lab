"""New words for the checker's feedback, never used in training (D-017). Same facts as build_pairs.feedback.

  original   the training wording
  messages   the feedback sentence is reworded; the text around it stays the same
  all        the feedback sentence and the text around it are both reworded
  noreason   the training note with the reason and the suggested action removed (D-018)
"""

VERB = {"pick_clean_then_place": "washed", "pick_heat_then_place": "warmed up", "pick_cool_then_place": "chilled"}


def message(e, tgt, task_type, hint):
    """hint: the admissible action behind E4/E5, or the repeat count for E1 (as returned by rule_critic.check)."""
    obj, rec = tgt["object"], tgt["receptacle"]
    if e == "E1":
        return f"This was already tried {hint} times and nothing new came of it. Pick another move."
    if e == "E2":
        return "That cannot be carried out from where you are now."
    if e == "E3":
        return f"Wrong item: the goal is about a {obj}. Leave this one where it is."
    if e == "E4":
        return f"A {obj} is within reach at this spot, so grab it before moving on."
    if e == "E5":
        return f"Before walking away, carry out '{hint}', because the goal depends on it."
    if e == "E6":
        v = next((v for k, v in VERB.items() if task_type.startswith(k)), "prepared")
        return f"The {obj} still has to be {v}, so it cannot go into the {rec} at this point."
    raise ValueError(e)


def no_reason(prompt, action, fb=None, suggested=None):
    """run_live.with_feedback without the reason; fb and suggested are deliberately ignored."""
    return prompt[: prompt.rindex("Your action:")] + (
        f"You proposed: '{action}'. A checker flagged it before it was executed.\n"
        "Choose your action again.\n\nYour action:")


def wrap(prompt, action, fb, suggested):
    """The reworded version of run_live.with_feedback."""
    sug = f" A better move would be: {suggested}." if suggested else ""
    return prompt[: prompt.rindex("Your action:")] + (
        f"Hold on. Your choice '{action}' was stopped and has not happened. Reason: {fb}{sug}\n"
        "What will you do instead?\n\nYour action:")

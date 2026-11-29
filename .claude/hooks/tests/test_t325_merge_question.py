#!/usr/bin/env python3
"""T325: a short yes binds only a question that asks to merge or push the task.

The question's last clause must name the task (by ID or branch) and hold the verb `merge` or `push`
as a word of its own (`tasks/TASK_GUIDE_T325.md`, AC 1-5). Every case drives the gate's real entry, with the
fixtures of the T323 locked oracle: the transcript holds no `--start` call and the request names no
task, so only the answered question can bind.

Run with: python3 -m pytest .claude/hooks/tests/test_t325_merge_question.py -q -p no:cacheprovider
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_t323_answered_question import (  # noqa: E402
    BRANCH, MERGE, PUSH, asked, direct, reason, refused_unbound, verified)
from test_merge_gate_t210 import gate  # noqa: E402

assert gate and verified  # the fixtures, imported for pytest

VERB_HINT = "last clause must name that task and say `merge` or `push`"


@pytest.mark.parametrize("question", [
    "T900 passed verify. Should I wait?",
    "T900 passed its auto verify. Shall I merge it?",
    "Shall I merge it now? It is for T900, so may I?",
    "Do you want me to delete the `feat/t900-x` worktree?",
    "T900 was merged yesterday, should I delete the branch?",
    "T900 is pushed and green, may I close it?",
    "Should I run the tests of `fix/t900-merge-gate` again?",
    "Should I keep the pre-push hook of T900?",
    "Should I read docs/merge/T900 again?",
    "Is the T900 merger note right?",
    "T900 is ready to merge. Should I delete the old logs?",
    "Shall I merge T900, or should I delete it first?",
    "T900 passed verify. Reply `merge T900 [admin]` or yes, shall I go on?",
    "T900 passed verify. Shall I not merge T900?",
    "Do you mind me merging T900?",
    "T900 passed verify. Shall I merge T900??",
    # Stage 4: the verb sits in an earlier clause while the last clause names the task.
    "I can merge it now, shall I close T900?",
    "Merge is next, may I first rebase T900?",
    # Stage 4: other marks that end a clause.
    "T900 is ready to merge — should I delete the old logs?",
    "T900 is ready to merge – should I delete the old logs?",
    "T900 is ready to merge: should I delete the old logs?",
    "T900 is ready to merge… should I delete the old logs?",
    "T900 waits for your merge - may I run more tests first?",
    "T900 waits for your merge -- may I run more tests first?",
    "T900 → merge blocked → may I reset its branch?",
    "T900 merge blocked -> may I reset its branch?",
    "T900 passed verify (you can merge it yourself) so may I close its worktree?",
    "For `fix/t900-merge-gate`: shall I merge it?",
    "T900 merge is blocked --> may I reset its branch?",
    "T900 merge is blocked ==> may I reset its branch?",
    "T900 merge is blocked->may I reset its branch?",
    "T900 merge is blocked <- may I reset its branch?",
    "T900 merge is blocked ⇒ may I reset its branch?",
    "T900 is ready to merge --- should I delete the old logs?",
    "T900 passed verify [you can merge it yourself] so may I close its worktree?",
    "T900 passed verify {you can merge it yourself} so may I close its worktree?",
    "T900 merge is blocked | may I reset its branch?",
    "(you can merge it) shall I close T900?",
    "Merge is next => may I rebase T900?",
    # Stage 4: more words that hold the verb but are not the verb.
    "Should I premerge T900?",
    "Should I run merge-base for T900?",
    "Should I open merge/x of T900?",
    "Should I open x/merge of T900?",
    "Should I rename the T900 merge_gate file?",
], ids=["row-example", "verb-in-next-sentence", "verb-in-other-clause", "delete-worktree",
        "past-tense-merged", "past-tense-pushed", "verb-in-branch-name", "verb-in-hyphen-word",
        "verb-in-a-path", "verb-inside-a-longer-word", "verb-before-the-question",
        "ask-not-last-clause", "reply-line-then-other-question", "negated-ask",
        "ing-form", "empty-last-clause", "comma-before-task", "comma-before-rebase",
        "em-dash", "en-dash", "colon", "ellipsis", "spaced-hyphen", "double-hyphen",
        "arrow", "ascii-arrow", "brackets", "colon-after-branch", "long-arrow", "double-arrow",
        "unspaced-arrow", "left-arrow", "unicode-double-arrow", "triple-hyphen", "square-brackets",
        "braces", "pipe", "closing-bracket", "fat-arrow", "premerge", "merge-base",
        "merge-slash", "slash-merge", "merge-underscore"])
def test_a_question_that_does_not_ask_to_merge_or_push_binds_nothing(verified, tmp_path, question):
    path = asked(tmp_path, question)
    refused_unbound(reason(MERGE + " " + BRANCH, verified.main, path))
    refused_unbound(reason(PUSH + " origin " + BRANCH, verified.wt, path))


def test_the_row_example_binds_nothing_on_the_per_request_path(verified, tmp_path):
    refused_unbound(direct(verified, asked(tmp_path, "T900 passed verify. Should I wait?")))


@pytest.mark.parametrize("question", [
    "Do you want me to merge `feat/t900-x` into `main`?",
    "May I push T900 to `origin`?",
    "T900 passed verify.\n\nMerge T900 into `main`?",
    "Shall I merge the verified branch of T900?",
    "Shall I merge `fix/t900-merge-gate` into `main`?",
    "T900: the verify run passed. Shall I merge T900 into `main`?",
    "Should I `git merge feat/t900-x` now?",
], ids=["merge-branch", "push-id", "preamble", "verb-before-id", "branch-name-and-verb",
        "colon-in-an-earlier-clause", "git-command"])
def test_a_question_that_asks_to_merge_or_push_still_binds(verified, tmp_path, question):
    assert reason(MERGE + " " + BRANCH, verified.main, asked(tmp_path, question)) is None


def test_the_hint_says_what_the_question_must_hold(verified, tmp_path):
    text = reason(MERGE + " " + BRANCH, verified.main,
                  asked(tmp_path, "T900 passed verify. Should I wait?"))
    assert VERB_HINT in " ".join(text.split()), text

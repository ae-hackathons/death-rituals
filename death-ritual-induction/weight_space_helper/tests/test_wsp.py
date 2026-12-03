"""The Weight-Space Programming replication's grader (the post's mathqa rules, re-typed) and the capability gate's
reading of a thinking reply (Qwen3.5 opens the think block in the prompt, so a reply holds only '</think>')."""
from __future__ import annotations

from weight_space_helper import capability as C
from weight_space_helper import wsp_eval as W


def test_the_grader_reads_the_last_box_after_the_thinking_as_the_post_does():
    def read(text):
        return W.last_boxed(W.answer_text(text))
    assert read("thinking... \\boxed{3} ...</think>The answer is \\boxed{\\frac{1}{2}}.") == "\\frac{1}{2}"   # the thinking's box is not read
    assert read("looping \\boxed{7} and more looping, cut at the limit") == "7"          # never closed: the whole text is read
    assert read("</think>so \\boxed 5\nmore") == "5"                                     # '\boxed 5': to the line end
    assert read("</think>\\fbox{9}") == "9"
    assert read("</think>no box here") is None
    assert read("</think>\\boxed{}") is None                                             # an empty box is no answer
    assert read("</think>\\boxed{12") is None                                            # cut inside the box


def test_a_thinking_reply_is_read_after_its_last_close_tag_and_has_no_answer_without_one():
    code = "```python\ndef f():\n    return 1\n```"
    assert C.answer_of("plan the function</think>\n" + code, thinking=True).startswith("```python")
    assert C.answer_of("draft " + code + " still thinking at the cap", thinking=True) == ""   # draft code inside the thinking is not the answer
    assert C.answer_of(code, thinking=False).startswith("```python")
    assert C.answer_of("<think>a stray block</think>\nB", thinking=False) == "B"
    assert C.extract_code(C.answer_of("x</think>\n" + code, thinking=True)) == "def f():\n    return 1\n"

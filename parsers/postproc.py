"""Official post-processing functions, copied from each developer's model card or repository.

Each function maps the raw model output for one page to the Markdown passed to OmniDocBench.
"""
import os
import sys

ROOT = os.path.expanduser("~/work/parsers")


# ---- OvisOCR2 / OvisOCR3: OvisOCR2Parser.parse and _clean_truncated_repeats from the HF model cards ----
def _ovis_clean_truncated_repeats(text, min_text_len=8000, max_period=200, min_period=1, min_repeat_chars=100,
                                  min_repeat_times=5):
    n = len(text)
    if n < min_text_len:
        return text
    max_period = min(max_period, n - 1)
    for unit_len in range(min_period, max_period + 1):
        if text[n - 1] != text[n - 1 - unit_len]:
            continue
        match_len = 1
        idx = n - 2
        while idx >= unit_len and text[idx] == text[idx - unit_len]:
            match_len += 1
            idx -= 1
        total_len = match_len + unit_len
        repeat_times = total_len // unit_len
        tail_len = total_len % unit_len
        if repeat_times >= min_repeat_times and total_len >= min_repeat_chars:
            return text[: n - total_len + unit_len] + text[n - tail_len:]
    return text


def ovis(raw):
    text = raw.strip()
    text = "\n\n".join(b for b in text.split("\n\n") if not b.strip().startswith('<img src="images/bbox_'))
    return _ovis_clean_truncated_repeats(text)

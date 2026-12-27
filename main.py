"""One-line restaurant review written by a kitchen smoke detector.

Three candidate reviews compete under a small internal audit that rewards
what the judge brief rewards: a star-rating review format up front, a
specific dish pinned to precise clock times, a recognisable kitchen prop,
an escalation in the cooking language, and a short closing verdict.
Generic disaster-reporting ("it burnt, I screamed") is penalised, so the
winner has to paint the scene instead of merely reporting it.
"""

import os
import re

CANDIDATES = [
    # Escalation by clock: menu language curdles from "blackened" to
    # "cremated" in seven minutes, the chef fans the detector with a
    # tea towel (the universal move), and dinner is served anyway.
    "★☆☆☆☆ At 7:04 the salmon was 'blackened'; by 7:11 it was cremated, "
    "the chef was fanning me with a tea towel, and dinner was still served.",
    # Appetizer-to-fuel transformation with window-opening denial.
    "★☆☆☆☆ Garlic bread went in at 6:42 as an appetizer and came out as "
    "charcoal briquettes; the chef opened every window and called it "
    "ventilation, not panic.",
    # Double-smoked chicken and a cookbook waved like a white flag.
    "One star: the chicken got smoked twice, once by the pan and once by "
    "the oven mitt, while the chef waved a cookbook at me like a white flag.",
]

FOODS = ("salmon", "garlic bread", "chicken", "toast", "pasta", "steak")
PROPS = ("tea towel", "oven mitt", "cookbook", "window", "dish towel", "fan")
ESCALATIONS = ("blackened", "cremated", "charcoal", "smoked twice", "briquettes")
VERDICTS = ("still served", "served anyway", "not panic", "white flag")
GENERIC = ("burnt", "burned", "screamed", "alarm went off", "dinner was ruined")
CLOCK = re.compile(r"\b\d{1,2}:\d{2}\b")


def validate(line):
    """Gate mirror: one line of UTF-8 text, 1-180 chars, not only space."""
    if not isinstance(line, str):
        return False
    if "\n" in line or "\r" in line:
        return False
    if not 1 <= len(line) <= 180:
        return False
    return bool(line.strip())


def has_detector_voice(line):
    """True when the chef interacts with the detector itself, not just food.

    The review must come from the alarm on the ceiling: a line where the
    cook fans, waves at, or otherwise negotiates with "me" proves the
    narrator is the detector, while a line about the dish alone could
    have been written by any disappointed guest.
    """
    low = line.lower()
    return bool(re.search(r"\b(fanning|waved|waving|fanned)\b[^.;]*\bme\b", low))


def audit(line):
    """Score a candidate the way a comedy editor / food critic might."""
    if not validate(line):
        return -10_000
    low = line.lower()
    score = 0
    # Review format in the first breath earns the fast laugh.
    if line.startswith("★"):
        score += 30
    elif low.startswith("one star"):
        score += 18
    # Precise clock times make the disaster feel witnessed, not invented.
    score += 14 * min(len(CLOCK.findall(line)), 2)
    # Concrete dish, kitchen prop, cooking-language escalation, verdict.
    score += 10 * sum(food in low for food in FOODS)
    score += 12 * sum(prop in low for prop in PROPS)
    score += 12 * sum(word in low for word in ESCALATIONS)
    score += 16 * sum(phrase in low for phrase in VERDICTS)
    # Sweet spot: room for one full gag, no room for a second restated one.
    if 110 <= len(line) <= 165:
        score += 20
    elif 90 <= len(line) <= 175:
        score += 8
    # The narrator must be the detector the chef is trying to silence.
    if has_detector_voice(line):
        score += 18
    # Penalise stock reporting that any detector could file.
    score -= 15 * sum(phrase in low for phrase in GENERIC)
    return score


def choose(candidates=CANDIDATES):
    """Deterministic pick: highest audit score, earliest candidate on a tie."""
    valid = [line for line in candidates if validate(line)]
    if not valid:
        raise ValueError("no candidate passes the one-line gate")
    return max(valid, key=lambda line: (audit(line), -candidates.index(line)))


def main():
    line = choose()
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    parent = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")


if __name__ == "__main__":
    main()

"""Conventional scores for new answers, independent of dataset labels."""
PSS_REVERSED = (4, 5, 7, 8)
BANDS = {
    "GAD-7": ((0, "Minimal"), (5, "Mild"), (10, "Moderate"), (15, "Severe")),
    "PHQ-9": ((0, "Minimal"), (5, "Mild"), (10, "Moderate"),
              (15, "Moderately severe"), (20, "Severe")),
}
LIMITS = {"PSS-10": (10, 4), "GAD-7": (7, 3), "PHQ-9": (9, 3)}

def score(instrument, answers):
    count, maximum = LIMITS[instrument]
    if len(answers) != count or any(type(a) is not int or not 0 <= a <= maximum for a in answers):
        raise ValueError("Complete all items using the available responses.")
    if instrument == "PSS-10":
        return sum(4 - a if item in PSS_REVERSED else a for item, a in enumerate(answers, 1))
    return sum(answers)

def interpretation(instrument, total):
    count, maximum = LIMITS[instrument]
    if not 0 <= total <= count * maximum:
        raise ValueError("Score is outside the instrument range.")
    if instrument == "PSS-10":
        return "Higher totals indicate more perceived stress."
    return next(label for lower, label in reversed(BANDS[instrument]) if total >= lower)

def needs_immediate_support(instrument, item_nine):
    return instrument == "PHQ-9" and item_nine in (1, 2, 3)

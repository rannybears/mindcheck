"""Educational wellness suggestions and a separate PHQ-9 support message."""
from utils.scoring import interpretation

WELLNESS = {
    "Sleep": "Keep a regular sleep and wake schedule and make time to wind down.",
    "Study": "Break a large task into smaller steps and schedule regular breaks.",
    "Movement": "Make time for physical activity you can comfortably do, such as walking.",
    "Relaxation": "Set aside a short break for slow breathing or an activity you find calming.",
    "Connection": "Check in with a friend, family member, classmate, or another person you trust.",
}
SUPPORT = ("If you?ve had thoughts of being better off dead or hurting yourself, please reach out "
           "to someone you trust now and contact a qualified mental health professional for support. "
           "If you may act on those thoughts or are in immediate danger, contact local emergency services "
           "or go to the nearest emergency department.")

def recommendations(instrument, total):
    band = interpretation(instrument, total)
    tips = [WELLNESS["Study"], WELLNESS["Connection"]]
    if band in ("Moderate", "Moderately severe", "Severe"):
        tips.insert(0, "Consider speaking with your campus guidance counselor or a qualified mental health professional.")
    else:
        tips.append("If symptoms persist or interfere with daily life, a counselor or health professional can help.")
    return tips

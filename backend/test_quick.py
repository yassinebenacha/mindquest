"""Test rapide des 5 phrases."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from emotion_detector import emotion_detector

phrases = [
    "Je me sens tres anxieux et stresse",
    "Je suis heureux et plein d energie aujourd hui",
    "Je me sens triste et seul",
    "Je suis en colere contre tout",
    "Je me sens normal rien de special",
]

for i, p in enumerate(phrases, 1):
    r = emotion_detector.detect_simple(p)
    print(f"{i}. {r['emoji']} {r['emotion_fr']} ({r['confidence']:.0%}) << {p}")

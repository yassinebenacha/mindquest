"""
MindQuest — Script de test pour le détecteur d'émotions
Teste les 5 phrases demandées dans l'étape 2/8.
"""

import sys
import os

# Ajouter le répertoire backend au path
sys.path.insert(0, os.path.dirname(__file__))

from emotion_detector import emotion_detector

# Les 5 phrases de test
TEST_PHRASES = [
    "Je me sens très anxieux et stressé",
    "Je suis heureux et plein d'énergie aujourd'hui",
    "Je me sens triste et seul",
    "Je suis en colère contre tout",
    "Je me sens normal, rien de spécial",
]

def main():
    print("=" * 60)
    print("  MindQuest — Test du Détecteur d'Émotions")
    print("  Modèle : bhadresh-savani/distilbert-base-uncased-emotion")
    print("=" * 60)
    print()

    for i, phrase in enumerate(TEST_PHRASES, 1):
        print(f"--- Test {i}/5 ---")
        print(f"  Texte : \"{phrase}\"")

        try:
            result = emotion_detector.detect_simple(phrase)
            print(f"  Émotion : {result['emoji']} {result['emotion_fr']} ({result['emotion']})")
            print(f"  Confiance : {result['confidence']:.2%}")
            print(f"  Scores : ", end="")
            scores_str = " | ".join(
                f"{k}: {v:.1%}" for k, v in sorted(
                    result["all_scores"].items(), key=lambda x: x[1], reverse=True
                )
            )
            print(scores_str)
        except Exception as e:
            print(f"  ERREUR : {e}")
        print()

    print("=" * 60)
    print("  Tests terminés !")
    print("=" * 60)


if __name__ == "__main__":
    main()

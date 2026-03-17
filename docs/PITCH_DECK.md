# 🏰 MindQuest — Pitch Deck
*Hackathon Game4Health 2026*

---

## Slide 1 : Titre & Tagline
**MINDQUEST**  
*L'aventure où chaque émotion devient une force.*  
(Sous-titre : Un RPG thérapeutique propulsé par l'IA explicable pour transformer le bien-être mental des jeunes).

---

## Slide 2 : Le Problème
**La Santé Mentale des Jeunes au Maroc : Une Urgence Silencieuse**
- **1 Marocain sur 3** rapporte avoir souffert de symptômes légers à sévères de dépression ou d'anxiété (OMS / Enquêtes nationales).
- **Stigmatisation** : Aller voir un psy reste un tabou majeur, surtout chez les jeunes.
- **Désengagement** : Les applications de santé mentale classiques (méditation, journaux) sont souvent abandonnées après quelques jours ("churn rate" de 90% au bout d'une semaine).

---

## Slide 3 : La Solution — MindQuest
**Gamifier la thérapie pour engager, rassurer et soigner.**
- **Une IA Empathique** : Détection des émotions par NLP (DistilBERT) en temps réel.
- **Génération de Quêtes (Gemini AI)** : Les exercices cognitivo-comportementaux (CBT) deviennent des "quêtes" RPG (ex: Respiration 4-7-8 = *Quête du Souffle*).
- **Le Mentor (RAG)** : Un compagnon IA avec 100% de connaissances thérapeutiques validées.

*(Insérer schéma conceptuel : Joueur -> Détection Émotion -> Serveur -> Mentor / Quêtes -> Dashboard Médecin)*

---

## Slide 4 : Démo Live
**"Le parcours de Yassine, étudiant en période d'examens."**
1. Yassine exprime son stress à l'interface.
2. L'IA détecte la "Peur/Anxiété" (avec un score de confiance).
3. Le Game Engine génère une quête sur mesure basée en CBT (Respiration).
4. Yassine gagne des points de résilience (XP) et le Dashboard du Médecin enregistre les datas pour un suivi professionnel.

*(Transition fluide vers la Démo Live avec Yassine sur l'écran)*

---

## Slide 5 : Architecture Conceptuelle & Explicabilité (SHAP)
**Double Focus : L'utilisateur ET le Thérapeute.**
- **Stack 100% Open Source / Gratuit** : React/Vite + FastAPI + HuggingFace + LangChain + Gemini.
- **Pourquoi le modèle a choisi ça ? (L'Explicabilité)** : Nous intégrons **SHAP** (SHapley Additive exPlanations) pour le médecin. Le dashboard docteur montre *exactement* quels mots ("seul", "examen", "terreur") ont déclenché l'alerte.
=> *C'est un outil d'aide à la décision médicale, pas une boîte noire.*

---

## Slide 6 : Impact & Scalabilité
**Pourquoi MindQuest peut gagner et grandir ?**
- **Secteur de la "Digital Therapeutics (DTx)"** en pleine explosion.
- **Go-to-market** : Modèle B2B2C. Les cliniques, psychologues et mutuelles offrent MindQuest à leurs patients pour le suivi inter-séances.
- **Immersion locale** : Intégration à terme du dialecte marocain (Darija) via un modèle Whisper / LLM affiné.

---

## Slide 7 : L'Équipe
**Des bâtisseurs passionnés 🇲🇦**
- [Votre Nom] — Ingénieur Full-Stack IA / Visionnaire
- [Partenaire / Rôle] — (...si applicable)

*(Phrase de fin : "Rejoignez la quête. Transformons la santé mentale, un niveau à la fois.")*

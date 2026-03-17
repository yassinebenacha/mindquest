# 🎮 Script de Démo Live (MindQuest)

> **Durée estimée** : 3 minutes
> **Présentateur** : "Laissez-moi vous présenter Yassine. Yassine a 22 ans, il est en pleine semaine de partiels, et il n'a pas dormi depuis 2 jours. Il ouvre MindQuest."

---

## 🕒 Minute 1 : Onboarding & NLP (Le Joueur)

1. **Aller sur l'URL de production** (`https://mindquest.vercel.app`)
2. L'écran d'accueil cynématique s'affiche *("Bienvenue Héros...")*.
3. Redirection auto vers l'Interface RPG (`/game`).
4. **Action (Parler au chatbot)** :
   *Taper dans la barre d'analyse rapide (en bas à droite)* : 
   `"Je n'en peux plus, j'ai l'impression que je vais rater tous mes examens. Mon cœur bat super vite, je suis stressé."`
5. **Résultat attendu** :
   - Le badge de détection affiche "Peur / Anxiété 😰" avec ~95% de confiance.
   - Le système génère INSTANTANÉMENT une quête.

---

## 🕒 Minute 2 : Game Engine & RAG (L'Aventure)

1. **Montrer la Quête générée** :
   *Le présentateur pointe l'écran :* "Le Game Engine a compris son anxiété. Au lieu de lui dire cliniquement 'faites de la relaxation', le jeu lui propose 'La Quête du Souffle Sacré'."
   - Cliquez sur **[Étape Suivante]** dans le composant Quête. (Montrer le timer visuel de l'exercice 4-7-8).
   - Terminez la quête. (Bam ! Animation XP scintillante, gain de niveau).
2. **Action (RAG Chat)** :
   *Taper dans le chat principal (à gauche)* :
   `"J'ai fini la quête, mais je me sens encore un peu bloqué."`
3. **Résultat attendu** :
   - Le "Sage" (Mentor) répond avec une phrase empathique issue du RAG (Base CBT).
   - *Le présentateur insiste : "Ce n'est pas un bot au hasard : les réponses proviennent de notre base de connaissances clinique embarquée dans Qdrant vector database."*

---

## 🕒 Minute 3 : Le Dashboard Médecin & SHAP Explainability

1. **Action (Switch de rôle)** :
   Cliquer sur le bouton 🏥 **Dashboard** en haut à droite. (Url `/doctor`).
2. **Montrer le suivi pro** :
   - Le **Score de Bien-Être** (jauge verte/jaune/rouge).
   - La **Timeline** des émotions remontant l'anxiété de Yassine.
   - Les **Statistiques** (quêtes terminées montrant l'engagement clinique).
3. **Le "Killer Feature" (SHAP)** :
   *Le présentateur s'adresse au jury :* "Le problème de l'IA en médecine, c'est la boîte noire. Comment Yassine a-t-il été diagnostiqué 'Anxieux' ? Voici la réponse."
   - Pointer le **Nuage de Mots SHAP** en bas.
   - Montrer les mots en ROUGE liés aux insights récents ("rater", "examens", "cœur").
   - "Le médecin a maintenant une visibilité absolue sur les mots-clés qui déclenchent la souffrance du patient."

---

## ⚠️ PLAN B (Si incident réseau)
1. Garder les serveurs locaux ouverts (terminaux prêts `npm run dev` et `uvicorn main:app`).
2. Si Gemini rate (Quota), s'appuyer sur le texte de *fallback* codé en dur qui affichera quand même une quête.
3. Préparer 4 screenshots plein écran dans le dossier `docs/screenshots` au cas où la plateforme crashe littéralement.

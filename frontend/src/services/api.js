/**
 * MindQuest — Service API
 * Gère toutes les communications avec le backend FastAPI.
 */

import axios from 'axios';

// URL de base de l'API (configurée via env ou défaut)
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Client Axios configuré
const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Analyse les émotions dans un texte.
 * @param {string} text — Texte à analyser
 * @returns {Promise<Object>} — Résultat d'émotion
 */
export async function analyzeEmotion(text) {
  try {
    const response = await api.post('/api/analyze', { text });
    return response.data;
  } catch (error) {
    console.error('Erreur analyse émotion:', error);
    throw error;
  }
}

/**
 * Détecte l'émotion simplifiée (format FR + emoji).
 * @param {string} text — Texte à analyser
 * @returns {Promise<Object>} — { emotion, emotion_fr, emoji, confidence, all_scores }
 */
export async function detectEmotion(text) {
  try {
    const response = await api.post('/api/emotion', { text });
    return response.data;
  } catch (error) {
    console.error('Erreur détection émotion:', error);
    throw error;
  }
}

/**
 * Génère une quête thérapeutique.
 * @param {Object} params — Paramètres de la quête
 * @returns {Promise<Object>} — Quête générée
 */
export async function generateQuest({ emotion, context, difficulty = 'moyen', playerLevel = 1 }) {
  try {
    const response = await api.post('/api/quest', {
      emotion,
      context,
      difficulty,
      player_level: playerLevel,
    });
    return response.data;
  } catch (error) {
    console.error('Erreur génération quête:', error);
    throw error;
  }
}

/**
 * Envoie un message dans le chat thérapeutique.
 * @param {string} message — Message du joueur
 * @param {string|null} sessionId — ID de session
 * @param {Object|null} playerState — État du joueur
 * @returns {Promise<Object>} — Réponse du chat
 */
export async function sendChatMessage(message, sessionId = null, playerState = null) {
  try {
    const response = await api.post('/api/chat', {
      message,
      session_id: sessionId,
      player_state: playerState,
    });
    return response.data;
  } catch (error) {
    console.error('Erreur chat:', error);
    throw error;
  }
}

/**
 * Récupère l'explication SHAP pour une session.
 * @param {string} sessionId — ID de la session
 * @returns {Promise<Object>} — Explication SHAP
 */
export async function getExplanation(sessionId) {
  try {
    const response = await api.get(`/api/explain/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Erreur explication SHAP:', error);
    throw error;
  }
}

/**
 * Vérifie la santé de l'API.
 * @returns {Promise<Object>} — État de santé
 */
export async function checkHealth() {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('API non disponible:', error);
    throw error;
  }
}

export default api;

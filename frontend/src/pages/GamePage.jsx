/**
 * MindQuest — Page de Jeu
 * Interface principale du RPG avec chat, radar émotionnel, quêtes, et explications SHAP.
 */

import { useState, useCallback } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import ChatInterface from '../components/ChatInterface';
import EmotionRadar from '../components/EmotionRadar';
import QuestCard from '../components/QuestCard';
import ShapExplanation from '../components/ShapExplanation';
import { sendChatMessage, getExplanation } from '../services/api';

export default function GamePage() {
  const navigate = useNavigate();

  // État du jeu
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [currentEmotion, setCurrentEmotion] = useState(null);
  const [currentQuest, setCurrentQuest] = useState(null);
  const [shapExplanation, setShapExplanation] = useState(null);
  const [playerState, setPlayerState] = useState({
    player_name: 'Aventurier',
    level: 1,
    xp: 0,
    completed_quests: 0,
    mood_streak: 0,
  });

  // Panneau actif sur mobile (chat | radar | quest | shap)
  const [activePanel, setActivePanel] = useState('chat');

  // Calculer le XP nécessaire pour le niveau suivant
  const xpForNextLevel = playerState.level * 100;
  const xpProgress = (playerState.xp / xpForNextLevel) * 100;

  /**
   * Envoyer un message dans le chat
   */
  const handleSendMessage = useCallback(async (text) => {
    // Ajouter le message utilisateur
    const userMessage = { role: 'user', content: text, timestamp: new Date().toISOString() };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Appeler l'API
      const response = await sendChatMessage(text, sessionId, playerState);

      // Mettre à jour la session
      setSessionId(response.session_id);

      // Ajouter la réponse du compagnon
      const assistantMessage = {
        role: 'assistant',
        content: response.reply,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);

      // Mettre à jour l'émotion
      if (response.emotion) {
        setCurrentEmotion(response.emotion);
      }

      // Mettre à jour la quête
      if (response.quest) {
        setCurrentQuest(response.quest);
      }
    } catch (error) {
      // Message d'erreur convivial
      const errorMessage = {
        role: 'assistant',
        content: '🛡️ Oups ! Le réseau magique est perturbé... Assure-toi que le serveur backend est lancé sur http://localhost:8000. Réessaie dans quelques instants, brave aventurier ! ✨',
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, playerState]);

  /**
   * Demander l'explication SHAP
   */
  const handleRequestExplanation = useCallback(async () => {
    if (!sessionId) return;
    try {
      const explanation = await getExplanation(sessionId);
      setShapExplanation(explanation);
      setActivePanel('shap');
    } catch (error) {
      console.error('Erreur SHAP:', error);
    }
  }, [sessionId]);

  /**
   * Accepter une quête
   */
  const handleAcceptQuest = (quest) => {
    setPlayerState((prev) => ({ ...prev, current_quest: quest }));
  };

  /**
   * Terminer une quête
   */
  const handleCompleteQuest = (quest) => {
    setPlayerState((prev) => {
      const newXp = prev.xp + quest.xp_reward;
      const newLevel = newXp >= xpForNextLevel ? prev.level + 1 : prev.level;
      const remainingXp = newXp >= xpForNextLevel ? newXp - xpForNextLevel : newXp;

      return {
        ...prev,
        xp: remainingXp,
        level: newLevel,
        completed_quests: prev.completed_quests + 1,
        mood_streak: prev.mood_streak + 1,
      };
    });
    setCurrentQuest(null);
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Barre de navigation du jeu */}
      <header className="border-b border-white/10 bg-white/5 backdrop-blur-md px-4 py-3 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-4">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/')}
            className="text-2xl"
          >
            🏰
          </motion.button>
          <div>
            <h1 className="font-display text-lg text-white">MindQuest</h1>
            <p className="text-xs text-gray-500">RPG Thérapeutique</p>
          </div>
        </div>

        {/* Stats du joueur */}
        <div className="flex items-center gap-6">
          <div className="hidden sm:flex items-center gap-2">
            <span className="text-xs text-gray-400">🎭 Quêtes</span>
            <span className="text-sm font-bold text-mystic-300">{playerState.completed_quests}</span>
          </div>
          <div className="hidden sm:flex items-center gap-2">
            <span className="text-xs text-gray-400">🔥 Série</span>
            <span className="text-sm font-bold text-ember-400">{playerState.mood_streak}</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="text-right">
              <p className="text-xs text-gray-400">{playerState.player_name}</p>
              <p className="text-xs font-bold text-mystic-300">Niv. {playerState.level}</p>
            </div>
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
              flex items-center justify-center text-lg border-2 border-mystic-400/50">
              ⚔️
            </div>
          </div>
        </div>
      </header>

      {/* Barre XP */}
      <div className="px-4 py-1 bg-white/3">
        <div className="flex items-center gap-2">
          <span className="text-xs text-gray-500">XP</span>
          <div className="flex-1 xp-bar h-2">
            <motion.div
              className="xp-bar-fill h-full"
              animate={{ width: `${xpProgress}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
          <span className="text-xs text-gray-500 font-mono">{playerState.xp}/{xpForNextLevel}</span>
        </div>
      </div>

      {/* Navigation par onglets (mobile) */}
      <div className="flex lg:hidden border-b border-white/10 bg-white/5">
        {[
          { id: 'chat', icon: '💬', label: 'Chat' },
          { id: 'radar', icon: '🎭', label: 'Émotions' },
          { id: 'quest', icon: '🗡️', label: 'Quête' },
          { id: 'shap', icon: '🔍', label: 'SHAP' },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActivePanel(tab.id)}
            className={`flex-1 py-3 text-xs font-medium transition-all flex items-center justify-center gap-1 ${
              activePanel === tab.id
                ? 'text-mystic-300 border-b-2 border-mystic-500 bg-mystic-500/10'
                : 'text-gray-500 hover:text-gray-300'
            }`}
          >
            <span>{tab.icon}</span>
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Contenu principal — Layout flexible */}
      <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {/* Colonne Chat (gauche) */}
        <div className={`flex-1 flex flex-col min-h-0 ${activePanel !== 'chat' ? 'hidden lg:flex' : ''}`}>
          <div className="flex-1 min-h-0">
            <ChatInterface
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
            />
          </div>
        </div>

        {/* Colonne Panneau (droite) */}
        <div className={`lg:w-96 xl:w-[28rem] overflow-y-auto p-4 space-y-4 border-l border-white/5 bg-white/3 
          ${activePanel === 'chat' ? 'hidden lg:block' : ''}`}
        >
          {/* Radar émotionnel — toujours visible sur desktop, tab sur mobile */}
          <div className={activePanel !== 'radar' ? 'hidden lg:block' : ''}>
            <EmotionRadar
              emotions={currentEmotion?.all_emotions || []}
              dominantEmotion={currentEmotion?.dominant_emotion}
            />

            {/* Bouton d'explication SHAP */}
            {sessionId && (
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleRequestExplanation}
                className="w-full mt-3 px-4 py-2.5 rounded-xl text-sm font-medium text-mystic-300 
                  bg-mystic-500/10 border border-mystic-500/30 hover:bg-mystic-500/20 transition-all
                  flex items-center justify-center gap-2"
              >
                🔍 Comprendre cette analyse
              </motion.button>
            )}
          </div>

          {/* Quête actuelle */}
          <div className={activePanel !== 'quest' ? 'hidden lg:block' : ''}>
            {currentQuest ? (
              <QuestCard
                quest={currentQuest}
                onAccept={handleAcceptQuest}
                onComplete={handleCompleteQuest}
              />
            ) : (
              <div className="card-glass p-6 text-center">
                <div className="text-4xl mb-3 animate-float">🗡️</div>
                <p className="text-sm text-gray-400">
                  Parle avec Sage pour recevoir ta première quête !
                </p>
              </div>
            )}
          </div>

          {/* Explication SHAP */}
          <div className={activePanel !== 'shap' ? 'hidden lg:block' : ''}>
            {shapExplanation ? (
              <ShapExplanation explanation={shapExplanation} />
            ) : (
              <div className="card-glass p-6 text-center">
                <div className="text-4xl mb-3">🔍</div>
                <p className="text-sm text-gray-400">
                  L'explication SHAP apparaîtra ici après une analyse.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

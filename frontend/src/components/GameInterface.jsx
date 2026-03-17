/**
 * MindQuest — GameInterface
 * Interface de jeu principale intégrant ChatMentor, EmotionDisplay et QuestBoard.
 * Système XP/niveau persisté en localStorage.
 */

import { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import ChatMentor from './ChatMentor';
import EmotionDisplay from './EmotionDisplay';
import QuestBoard from './QuestBoard';
import { detectEmotion } from '../services/api';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Clé localStorage
const PLAYER_STATE_KEY = 'mindquest_player';

// XP nécessaire pour chaque niveau
const xpForLevel = (level) => level * 120;

/**
 * Charge l'état du joueur depuis localStorage
 */
function loadPlayerState() {
  try {
    const saved = localStorage.getItem(PLAYER_STATE_KEY);
    if (saved) return JSON.parse(saved);
  } catch { /* Ignore */ }
  return {
    name: 'Aventurier',
    level: 1,
    xp: 0,
    totalXp: 0,
    completedQuests: 0,
    badges: [],
  };
}

/**
 * Barre XP animée
 */
function XPBar({ xp, maxXp, level }) {
  const progress = maxXp > 0 ? (xp / maxXp) * 100 : 0;
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-gray-500">Niv. {level}</span>
      <div className="flex-1 xp-bar h-2.5">
        <motion.div
          className="xp-bar-fill h-full"
          animate={{ width: `${progress}%` }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
        />
      </div>
      <span className="text-xs text-gray-500 font-mono w-16 text-right">{xp}/{maxXp} XP</span>
    </div>
  );
}

/**
 * Composant GameInterface
 */
export default function GameInterface() {
  const navigate = useNavigate();

  // État du joueur (persisté en localStorage)
  const [player, setPlayer] = useState(loadPlayerState);

  // État du jeu
  const [currentEmotion, setCurrentEmotion] = useState(null);
  const [activeQuest, setActiveQuest] = useState(null);
  const [questLoading, setQuestLoading] = useState(false);
  const [emotionLoading, setEmotionLoading] = useState(false);

  // Panneau actif sur mobile
  const [mobileTab, setMobileTab] = useState('chat');

  // Persister l'état du joueur
  useEffect(() => {
    localStorage.setItem(PLAYER_STATE_KEY, JSON.stringify(player));
  }, [player]);

  /**
   * Analyser l'émotion d'un texte
   */
  const handleAnalyzeEmotion = useCallback(async (text) => {
    setEmotionLoading(true);
    try {
      const result = await detectEmotion(text);
      setCurrentEmotion(result);
      return result;
    } catch (error) {
      console.error('Erreur détection émotion:', error);
      return null;
    } finally {
      setEmotionLoading(false);
    }
  }, []);

  /**
   * Demander une nouvelle quête
   */
  const handleRequestQuest = useCallback(async () => {
    const emotion = currentEmotion?.emotion || 'joy';
    setQuestLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/quest/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ emotion, player_level: player.level }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const quest = await response.json();
      setActiveQuest(quest);
    } catch (error) {
      console.error('Erreur génération quête:', error);
    } finally {
      setQuestLoading(false);
    }
  }, [currentEmotion, player.level]);

  /**
   * Quête terminée → ajouter XP et badges
   */
  const handleQuestComplete = useCallback((reward) => {
    setPlayer((prev) => {
      let newXp = prev.xp + reward.xp;
      let newLevel = prev.level;

      // Level up si assez de XP
      while (newXp >= xpForLevel(newLevel)) {
        newXp -= xpForLevel(newLevel);
        newLevel++;
      }

      const newBadges = [...prev.badges];
      if (reward.badge && !newBadges.includes(reward.badge)) {
        newBadges.push(reward.badge);
      }

      return {
        ...prev,
        xp: newXp,
        level: newLevel,
        totalXp: prev.totalXp + reward.xp,
        completedQuests: prev.completedQuests + 1,
        badges: newBadges,
      };
    });
    setActiveQuest(null);
  }, []);

  const maxXp = xpForLevel(player.level);

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-white/10 bg-white/5 backdrop-blur-md px-4 py-3 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-3">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/')}
            className="text-2xl"
          >
            🏰
          </motion.button>
          <div>
            <h1 className="font-display text-lg text-gradient-purple">MindQuest</h1>
            <p className="text-xs text-gray-500">RPG Thérapeutique</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="hidden sm:flex items-center gap-3 text-xs">
            <span className="text-gray-400">🗡️ <span className="text-violet-400 font-bold">{player.completedQuests}</span> quêtes</span>
            <span className="text-gray-400">🏅 <span className="text-yellow-400 font-bold">{player.badges.length}</span> badges</span>
          </div>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/doctor')}
            className="px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-xs text-gray-400 
              hover:bg-white/10 hover:text-white transition-all hidden sm:flex items-center gap-1"
          >
            🏥 <span>Dashboard</span>
          </motion.button>
          <div className="flex items-center gap-2">
            <div className="text-right hidden sm:block">
              <p className="text-xs text-gray-400">{player.name}</p>
              <p className="text-xs font-bold text-violet-400">Niv. {player.level}</p>
            </div>
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-violet-600 to-emerald-600 flex items-center justify-center text-lg border-2 border-violet-400/50 animate-glow">
              ⚔️
            </div>
          </div>
        </div>
      </header>

      {/* Barre XP */}
      <div className="px-4 py-1.5 bg-white/3 border-b border-white/5">
        <XPBar xp={player.xp} maxXp={maxXp} level={player.level} />
      </div>

      {/* Navigation mobile */}
      <div className="flex lg:hidden border-b border-white/10 bg-white/5">
        {[
          { id: 'chat', icon: '💬', label: 'Mentor' },
          { id: 'emotion', icon: '🎭', label: 'Émotion' },
          { id: 'quest', icon: '🗡️', label: 'Quête' },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setMobileTab(tab.id)}
            className={`flex-1 py-3 text-xs font-medium flex items-center justify-center gap-1 transition-all ${
              mobileTab === tab.id
                ? 'text-mystic-300 border-b-2 border-mystic-500 bg-mystic-500/10'
                : 'text-gray-500 hover:text-gray-300'
            }`}
          >
            <span>{tab.icon}</span>
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Contenu principal */}
      <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {/* Colonne Chat (gauche) */}
        <div className={`flex-1 min-h-0 ${mobileTab !== 'chat' ? 'hidden lg:block' : ''}`}>
          <ChatMentor currentEmotion={currentEmotion?.emotion || 'joy'} />
        </div>

        {/* Colonne Panneaux (droite) */}
        <div className={`lg:w-96 xl:w-[28rem] overflow-y-auto p-4 space-y-4 border-l border-white/5 bg-white/3
          ${mobileTab === 'chat' ? 'hidden lg:block' : ''}`}
        >
          {/* Détection d'émotion */}
          <div className={mobileTab !== 'emotion' ? 'hidden lg:block' : ''}>
            <EmotionDisplay emotionData={currentEmotion} isLoading={emotionLoading} />

            {/* Bouton analyser */}
            <div className="mt-3">
              <QuickAnalyze onAnalyze={handleAnalyzeEmotion} isLoading={emotionLoading} />
            </div>
          </div>

          {/* Tableau de quêtes */}
          <div className={mobileTab !== 'quest' ? 'hidden lg:block' : ''}>
            <QuestBoard
              quest={activeQuest}
              onQuestComplete={handleQuestComplete}
              onRequestQuest={handleRequestQuest}
              isLoading={questLoading}
            />
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * Mini-composant d'analyse rapide
 */
function QuickAnalyze({ onAnalyze, isLoading }) {
  const [text, setText] = useState('');

  const handleSubmit = async () => {
    if (!text.trim() || isLoading) return;
    await onAnalyze(text.trim());
    setText('');
  };

  return (
    <div className="card-glass p-4">
      <p className="text-xs text-gray-400 mb-2">🎭 Analyse rapide d'émotion</p>
      <div className="flex gap-2">
        <input
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
          placeholder="Écris comment tu te sens..."
          className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white 
            placeholder:text-gray-500 focus:outline-none focus:border-mystic-500/50 transition-colors"
          disabled={isLoading}
        />
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleSubmit}
          disabled={!text.trim() || isLoading}
          className="px-3 py-2 rounded-lg bg-mystic-600/30 text-mystic-300 text-sm 
            hover:bg-mystic-600/50 disabled:opacity-40 transition-all"
        >
          {isLoading ? '...' : '🔍'}
        </motion.button>
      </div>
    </div>
  );
}

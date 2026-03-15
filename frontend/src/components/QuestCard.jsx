/**
 * MindQuest — Composant QuestCard
 * Carte de quête RPG avec difficulté, récompenses XP, étapes, et animations.
 */

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

// Configuration visuelle par catégorie
const CATEGORY_CONFIG = {
  respiration: { icon: '🌬️', color: 'from-blue-500/20 to-cyan-500/20', border: 'border-blue-500/30' },
  'méditation': { icon: '🧘', color: 'from-purple-500/20 to-indigo-500/20', border: 'border-purple-500/30' },
  journal: { icon: '📝', color: 'from-amber-500/20 to-yellow-500/20', border: 'border-amber-500/30' },
  mouvement: { icon: '🏃', color: 'from-green-500/20 to-emerald-500/20', border: 'border-green-500/30' },
  social: { icon: '🤝', color: 'from-pink-500/20 to-rose-500/20', border: 'border-pink-500/30' },
  'créativité': { icon: '🎨', color: 'from-orange-500/20 to-red-500/20', border: 'border-orange-500/30' },
  gratitude: { icon: '🙏', color: 'from-yellow-500/20 to-amber-500/20', border: 'border-yellow-500/30' },
  'défi_cognitif': { icon: '🧠', color: 'from-violet-500/20 to-purple-500/20', border: 'border-violet-500/30' },
};

// Configuration de difficulté
const DIFFICULTY_CONFIG = {
  facile: { label: 'Facile', color: 'text-green-400', stars: 1 },
  moyen: { label: 'Moyen', color: 'text-yellow-400', stars: 2 },
  difficile: { label: 'Difficile', color: 'text-red-400', stars: 3 },
};

/**
 * Composant QuestCard
 * @param {Object} props
 * @param {Object} props.quest — Données de la quête
 * @param {Function} props.onAccept — Callback quand le joueur accepte la quête
 * @param {Function} props.onComplete — Callback quand le joueur termine la quête
 */
export default function QuestCard({ quest, onAccept, onComplete }) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [completedSteps, setCompletedSteps] = useState(new Set());
  const [isAccepted, setIsAccepted] = useState(false);

  if (!quest) return null;

  const categoryConfig = CATEGORY_CONFIG[quest.category] || CATEGORY_CONFIG.journal;
  const difficultyConfig = DIFFICULTY_CONFIG[quest.difficulty] || DIFFICULTY_CONFIG.moyen;
  const allStepsCompleted = quest.steps && completedSteps.size === quest.steps.length;

  // Marquer une étape comme complétée
  const toggleStep = (stepOrder) => {
    const newCompleted = new Set(completedSteps);
    if (newCompleted.has(stepOrder)) {
      newCompleted.delete(stepOrder);
    } else {
      newCompleted.add(stepOrder);
    }
    setCompletedSteps(newCompleted);
  };

  // Accepter la quête
  const handleAccept = () => {
    setIsAccepted(true);
    setIsExpanded(true);
    onAccept?.(quest);
  };

  // Terminer la quête
  const handleComplete = () => {
    onComplete?.(quest);
  };

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 30, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: -20, scale: 0.95 }}
      transition={{ duration: 0.5, ease: 'easeOut' }}
      className={`card-glass overflow-hidden border ${categoryConfig.border}`}
    >
      {/* En-tête de la quête */}
      <div
        className={`bg-gradient-to-r ${categoryConfig.color} p-5 cursor-pointer`}
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xl">{categoryConfig.icon}</span>
              <h3 className="font-display text-lg text-white">{quest.title}</h3>
            </div>
            <p className="text-sm text-gray-300 line-clamp-2">{quest.description}</p>
          </div>
          <motion.span
            animate={{ rotate: isExpanded ? 180 : 0 }}
            className="text-gray-400 text-xl ml-2 mt-1"
          >
            ▼
          </motion.span>
        </div>

        {/* Badges */}
        <div className="flex items-center gap-3 mt-3 flex-wrap">
          {/* Difficulté */}
          <span className={`text-xs font-semibold ${difficultyConfig.color} flex items-center gap-1`}>
            {'⭐'.repeat(difficultyConfig.stars)} {difficultyConfig.label}
          </span>

          {/* XP */}
          <span className="text-xs font-bold text-yellow-400 flex items-center gap-1">
            ✨ {quest.xp_reward} XP
          </span>

          {/* Durée */}
          <span className="text-xs text-gray-400 flex items-center gap-1">
            ⏱️ {quest.estimated_duration} min
          </span>

          {/* Objectif */}
          {quest.therapeutic_goal && (
            <span className="text-xs text-mystic-300 flex items-center gap-1">
              🎯 {quest.therapeutic_goal.substring(0, 40)}...
            </span>
          )}
        </div>
      </div>

      {/* Contenu étendu */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden"
          >
            <div className="p-5 space-y-4">
              {/* Objectif thérapeutique */}
              {quest.therapeutic_goal && (
                <div className="bg-mystic-900/30 rounded-lg p-3 border border-mystic-700/30">
                  <p className="text-xs text-mystic-400 mb-1">🎯 Objectif thérapeutique</p>
                  <p className="text-sm text-gray-200">{quest.therapeutic_goal}</p>
                </div>
              )}

              {/* Étapes */}
              {quest.steps && quest.steps.length > 0 && (
                <div className="space-y-2">
                  <p className="text-xs text-gray-400 uppercase tracking-wider font-semibold">
                    📋 Étapes ({completedSteps.size}/{quest.steps.length})
                  </p>

                  {/* Barre de progression */}
                  <div className="xp-bar">
                    <motion.div
                      className="xp-bar-fill"
                      initial={{ width: 0 }}
                      animate={{
                        width: `${quest.steps.length > 0 ? (completedSteps.size / quest.steps.length) * 100 : 0}%`,
                      }}
                    />
                  </div>

                  {quest.steps.map((step) => {
                    const isCompleted = completedSteps.has(step.order);
                    return (
                      <motion.div
                        key={step.order}
                        layout
                        className={`flex items-start gap-3 p-3 rounded-lg transition-all cursor-pointer ${
                          isCompleted
                            ? 'bg-green-500/10 border border-green-500/30'
                            : 'bg-white/5 border border-white/5 hover:bg-white/10'
                        }`}
                        onClick={() => isAccepted && toggleStep(step.order)}
                        whileTap={isAccepted ? { scale: 0.98 } : {}}
                      >
                        {/* Checkbox */}
                        <motion.div
                          animate={{
                            scale: isCompleted ? [1, 1.3, 1] : 1,
                            backgroundColor: isCompleted ? '#22c55e' : 'rgba(255,255,255,0.1)',
                          }}
                          className="w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5 border border-white/20"
                        >
                          {isCompleted && (
                            <motion.span
                              initial={{ scale: 0 }}
                              animate={{ scale: 1 }}
                              className="text-white text-xs"
                            >
                              ✓
                            </motion.span>
                          )}
                        </motion.div>

                        {/* Contenu de l'étape */}
                        <div className="flex-1 min-w-0">
                          <p className={`text-sm font-medium ${isCompleted ? 'text-green-300 line-through' : 'text-white'}`}>
                            {step.title}
                          </p>
                          <p className={`text-xs mt-1 ${isCompleted ? 'text-green-400/60' : 'text-gray-400'}`}>
                            {step.description}
                          </p>
                          <p className="text-xs text-gray-500 mt-1">
                            ⏱️ {step.duration_minutes} min
                          </p>
                        </div>
                      </motion.div>
                    );
                  })}
                </div>
              )}

              {/* Boutons d'action */}
              <div className="flex gap-3 pt-2">
                {!isAccepted ? (
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={handleAccept}
                    className="btn-magic flex-1 flex items-center justify-center gap-2"
                  >
                    <span>⚔️</span> Accepter la Quête
                  </motion.button>
                ) : allStepsCompleted ? (
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={handleComplete}
                    className="flex-1 px-6 py-3 rounded-xl font-semibold text-white transition-all
                      bg-gradient-to-r from-yellow-500 to-amber-500 glow-gold"
                  >
                    🏆 Réclamer la Récompense ({quest.xp_reward} XP)
                  </motion.button>
                ) : (
                  <div className="flex-1 px-6 py-3 rounded-xl font-semibold text-center text-gray-400
                    bg-white/5 border border-white/10">
                    🗡️ Quête en cours... ({completedSteps.size}/{quest.steps?.length || 0})
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}

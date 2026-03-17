/**
 * MindQuest — QuestBoard
 * Affiche la quête active avec ses étapes, progression,
 * bouton "Étape Suivante" / "Quête Terminée", et animation de récompense XP.
 */

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

// Emojis de difficulté
function DifficultyStars({ level }) {
  return (
    <span className="flex gap-0.5">
      {Array.from({ length: 5 }, (_, i) => (
        <span key={i} className={`text-xs ${i < level ? 'text-yellow-400' : 'text-gray-700'}`}>⭐</span>
      ))}
    </span>
  );
}

// Timer pour l'étape courante
function StepTimer({ durationSeconds, isActive, onComplete }) {
  const [remaining, setRemaining] = useState(durationSeconds);

  useEffect(() => {
    setRemaining(durationSeconds);
  }, [durationSeconds]);

  useEffect(() => {
    if (!isActive || remaining <= 0) {
      if (remaining <= 0 && isActive && onComplete) onComplete();
      return;
    }
    const timer = setInterval(() => setRemaining((r) => r - 1), 1000);
    return () => clearInterval(timer);
  }, [isActive, remaining, onComplete]);

  const minutes = Math.floor(remaining / 60);
  const seconds = remaining % 60;
  const progress = durationSeconds > 0 ? ((durationSeconds - remaining) / durationSeconds) * 100 : 0;

  return (
    <div className="mt-3">
      <div className="flex items-center justify-between text-xs text-gray-400 mb-1">
        <span>⏱️ Temps restant</span>
        <span className="font-mono text-white">{minutes}:{seconds.toString().padStart(2, '0')}</span>
      </div>
      <div className="h-2 bg-white/10 rounded-full overflow-hidden">
        <motion.div
          className="h-full bg-gradient-to-r from-mystic-500 to-mystic-400 rounded-full"
          animate={{ width: `${progress}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
    </div>
  );
}

// Popup de récompense XP
function RewardPopup({ reward, onClose }) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.5 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.5 }}
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm"
      onClick={onClose}
    >
      <motion.div
        initial={{ y: 30 }}
        animate={{ y: 0 }}
        className="card-glass p-8 text-center max-w-sm mx-4"
        onClick={(e) => e.stopPropagation()}
      >
        <motion.div
          initial={{ scale: 0, rotate: -30 }}
          animate={{ scale: 1, rotate: 0 }}
          transition={{ type: 'spring', stiffness: 200, delay: 0.2 }}
          className="text-6xl mb-4"
        >
          🏆
        </motion.div>
        <h3 className="font-display text-2xl text-yellow-400 mb-2">Quête Accomplie !</h3>
        <p className="text-gray-300 mb-4">{reward.message}</p>

        <div className="flex items-center justify-center gap-4 mb-4">
          <div className="text-center">
            <motion.p
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.4, type: 'spring' }}
              className="text-3xl font-bold text-mystic-300"
            >
              +{reward.xp}
            </motion.p>
            <p className="text-xs text-gray-500">Points XP</p>
          </div>
          {reward.badge && (
            <div className="text-center">
              <motion.p
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.6, type: 'spring' }}
                className="text-3xl"
              >
                {reward.badge.split(' ')[0]}
              </motion.p>
              <p className="text-xs text-gray-500">Badge</p>
            </div>
          )}
        </div>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={onClose}
          className="btn-magic px-6 py-2 text-sm"
        >
          ✨ Continuer l'aventure
        </motion.button>
      </motion.div>
    </motion.div>
  );
}

/**
 * Composant QuestBoard
 * @param {Object|null} quest — Quête active (format v2)
 * @param {Function} onQuestComplete — Callback quand la quête est terminée (reçoit le reward)
 * @param {Function} onRequestQuest — Callback pour demander une nouvelle quête
 * @param {boolean} isLoading — Chargement en cours
 */
export default function QuestBoard({
  quest = null,
  onQuestComplete = () => {},
  onRequestQuest = () => {},
  isLoading = false,
}) {
  const [currentStep, setCurrentStep] = useState(0);
  const [timerActive, setTimerActive] = useState(false);
  const [showReward, setShowReward] = useState(false);
  const [completedSteps, setCompletedSteps] = useState(new Set());

  // Reset quand la quête change
  useEffect(() => {
    setCurrentStep(0);
    setTimerActive(false);
    setCompletedSteps(new Set());
  }, [quest?.id]);

  const totalSteps = quest?.steps?.length || 0;
  const isLastStep = currentStep >= totalSteps - 1;
  const allCompleted = completedSteps.size >= totalSteps;
  const activeStep = quest?.steps?.[currentStep];

  const handleNextStep = () => {
    setCompletedSteps((prev) => new Set([...prev, currentStep]));
    setTimerActive(false);

    if (isLastStep) {
      // Quête terminée !
      setShowReward(true);
    } else {
      setCurrentStep((prev) => prev + 1);
    }
  };

  const handleCloseReward = () => {
    setShowReward(false);
    if (quest?.reward) {
      onQuestComplete(quest.reward);
    }
  };

  return (
    <>
      <div className="card-glass p-5">
        <h3 className="font-display text-lg text-white flex items-center gap-2 mb-4">
          <span className="text-2xl">🗡️</span>
          Tableau de Quêtes
        </h3>

        <AnimatePresence mode="wait">
          {/* Pas de quête active */}
          {!quest && !isLoading && (
            <motion.div
              key="no-quest"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="text-center py-8"
            >
              <div className="text-5xl mb-3 animate-float">⚔️</div>
              <p className="text-sm text-gray-400 mb-4">
                Aucune quête active. Parle à Sage pour en recevoir une !
              </p>
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={onRequestQuest}
                className="btn-magic text-sm px-5 py-2"
              >
                🗺️ Demander une quête
              </motion.button>
            </motion.div>
          )}

          {/* Chargement */}
          {isLoading && (
            <motion.div
              key="loading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="text-center py-8"
            >
              <div className="w-12 h-12 rounded-full border-4 border-mystic-500/30 border-t-mystic-500 animate-spin mx-auto mb-4" />
              <p className="text-sm text-gray-400">Génération de la quête...</p>
            </motion.div>
          )}

          {/* Quête active */}
          {quest && !isLoading && (
            <motion.div
              key={quest.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
            >
              {/* Titre + difficulté */}
              <div className="mb-4">
                <h4 className="font-display text-white text-lg">{quest.title}</h4>
                <div className="flex items-center gap-3 mt-1">
                  <DifficultyStars level={quest.difficulty} />
                  <span className="text-xs text-gray-500">|</span>
                  <span className="text-xs text-mystic-300">{quest.reward?.xp} XP</span>
                  <span className="text-xs text-gray-500">|</span>
                  <span className="text-xs text-gray-400 capitalize">{quest.emotion_target}</span>
                </div>
              </div>

              {/* Description */}
              <p className="text-sm text-gray-400 mb-4 leading-relaxed italic">
                "{quest.description}"
              </p>

              {/* Progression */}
              <div className="flex items-center gap-2 mb-4">
                <span className="text-xs text-gray-500">Progression</span>
                <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-green-500 to-emerald-400 rounded-full"
                    animate={{ width: `${(completedSteps.size / totalSteps) * 100}%` }}
                  />
                </div>
                <span className="text-xs text-gray-400 font-mono">{completedSteps.size}/{totalSteps}</span>
              </div>

              {/* Liste des étapes */}
              <div className="space-y-2 mb-4">
                {quest.steps.map((step, i) => {
                  const isCompleted = completedSteps.has(i);
                  const isCurrent = i === currentStep && !allCompleted;

                  return (
                    <motion.div
                      key={i}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className={`p-3 rounded-lg border ${
                        isCurrent
                          ? 'bg-mystic-500/10 border-mystic-500/30'
                          : isCompleted
                            ? 'bg-green-500/5 border-green-500/20'
                            : 'bg-white/3 border-white/5 opacity-50'
                      }`}
                    >
                      <div className="flex items-start gap-2">
                        <span className={`text-sm mt-0.5 ${
                          isCompleted ? 'text-green-400' : isCurrent ? 'text-mystic-300' : 'text-gray-600'
                        }`}>
                          {isCompleted ? '✅' : isCurrent ? '▶️' : `${step.step_num}.`}
                        </span>
                        <div className="flex-1">
                          <p className={`text-sm ${
                            isCurrent ? 'text-white' : isCompleted ? 'text-gray-400 line-through' : 'text-gray-500'
                          }`}>
                            {step.instruction}
                          </p>
                          <span className="text-xs text-gray-600 mt-1 inline-block">
                            ⏱️ {Math.ceil(step.duration_seconds / 60)} min
                          </span>
                        </div>
                      </div>

                      {/* Timer pour l'étape active */}
                      {isCurrent && timerActive && (
                        <StepTimer
                          durationSeconds={step.duration_seconds}
                          isActive={timerActive}
                          onComplete={() => {}}
                        />
                      )}
                    </motion.div>
                  );
                })}
              </div>

              {/* Boutons */}
              {!allCompleted && (
                <div className="flex gap-2">
                  {!timerActive && (
                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      onClick={() => setTimerActive(true)}
                      className="flex-1 py-2.5 rounded-xl text-sm font-medium text-mystic-300 
                        bg-mystic-500/10 border border-mystic-500/30 hover:bg-mystic-500/20 transition-all"
                    >
                      ⏱️ Lancer le timer
                    </motion.button>
                  )}
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={handleNextStep}
                    className="flex-1 btn-magic py-2.5 text-sm"
                  >
                    {isLastStep ? '🏆 Terminer la quête' : '➡️ Étape suivante'}
                  </motion.button>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Popup de récompense */}
      <AnimatePresence>
        {showReward && quest?.reward && (
          <RewardPopup reward={quest.reward} onClose={handleCloseReward} />
        )}
      </AnimatePresence>
    </>
  );
}

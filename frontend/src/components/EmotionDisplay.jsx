/**
 * MindQuest — Composant EmotionDisplay
 * Affiche l'émotion détectée avec son emoji, label FR et pourcentage.
 * Animation douce lors du changement d'émotion (Framer Motion).
 */

import { motion, AnimatePresence } from 'framer-motion';

// Couleurs de fond par émotion
const EMOTION_COLORS = {
  sadness:  { bg: 'from-blue-500/20 to-blue-700/10',   ring: 'ring-blue-500/40',   text: 'text-blue-300' },
  joy:      { bg: 'from-yellow-500/20 to-amber-600/10', ring: 'ring-yellow-500/40', text: 'text-yellow-300' },
  love:     { bg: 'from-pink-500/20 to-rose-600/10',    ring: 'ring-pink-500/40',   text: 'text-pink-300' },
  anger:    { bg: 'from-red-500/20 to-red-700/10',      ring: 'ring-red-500/40',    text: 'text-red-300' },
  fear:     { bg: 'from-purple-500/20 to-violet-700/10', ring: 'ring-purple-500/40', text: 'text-purple-300' },
  surprise: { bg: 'from-green-500/20 to-emerald-700/10', ring: 'ring-green-500/40',  text: 'text-green-300' },
};

/**
 * Barre de progression circulaire animée
 */
function CircularProgress({ value, size = 120, strokeWidth = 8, color = '#8040ff' }) {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (value / 100) * circumference;

  return (
    <svg width={size} height={size} className="transform -rotate-90">
      {/* Cercle de fond */}
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke="rgba(255,255,255,0.08)"
        strokeWidth={strokeWidth}
      />
      {/* Cercle de progression */}
      <motion.circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeDasharray={circumference}
        initial={{ strokeDashoffset: circumference }}
        animate={{ strokeDashoffset: offset }}
        transition={{ duration: 1, ease: 'easeOut' }}
      />
    </svg>
  );
}

/**
 * Composant EmotionDisplay
 * @param {Object} props
 * @param {Object|null} props.emotionData — Données d'émotion du backend
 *   { emotion: string, emotion_fr: string, emoji: string, confidence: float, all_scores: object }
 * @param {boolean} props.isLoading — Indicateur de chargement
 */
export default function EmotionDisplay({ emotionData = null, isLoading = false }) {
  const colors = emotionData
    ? EMOTION_COLORS[emotionData.emotion] || EMOTION_COLORS.joy
    : null;

  const confidencePercent = emotionData
    ? Math.round(emotionData.confidence * 100)
    : 0;

  return (
    <div className="card-glass p-6">
      {/* Titre */}
      <h3 className="font-display text-lg text-white flex items-center gap-2 mb-5">
        <span className="text-2xl">🎭</span>
        Émotion Détectée
      </h3>

      <AnimatePresence mode="wait">
        {/* État de chargement */}
        {isLoading && (
          <motion.div
            key="loading"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex flex-col items-center py-6"
          >
            <div className="w-16 h-16 rounded-full border-4 border-mystic-500/30 border-t-mystic-500 animate-spin mb-4" />
            <p className="text-sm text-gray-400">Analyse en cours...</p>
          </motion.div>
        )}

        {/* Aucune émotion détectée */}
        {!isLoading && !emotionData && (
          <motion.div
            key="empty"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="text-center py-8"
          >
            <div className="text-5xl mb-3 opacity-30">🎭</div>
            <p className="text-sm text-gray-500">
              Envoie un message pour analyser tes émotions
            </p>
          </motion.div>
        )}

        {/* Émotion détectée */}
        {!isLoading && emotionData && (
          <motion.div
            key={emotionData.emotion}
            initial={{ opacity: 0, scale: 0.9, y: 10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.9, y: -10 }}
            transition={{ duration: 0.4, ease: 'easeOut' }}
          >
            {/* Affichage principal — emoji + cercle */}
            <div className="flex items-center justify-center mb-5">
              <div className="relative">
                <CircularProgress
                  value={confidencePercent}
                  size={130}
                  strokeWidth={8}
                  color={colors?.text.replace('text-', '').includes('blue') ? '#60a5fa'
                    : colors?.text.includes('yellow') ? '#fbbf24'
                    : colors?.text.includes('pink') ? '#f472b6'
                    : colors?.text.includes('red') ? '#ef4444'
                    : colors?.text.includes('purple') ? '#a78bfa'
                    : colors?.text.includes('green') ? '#34d399'
                    : '#8040ff'}
                />
                {/* Emoji centré dans le cercle */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <motion.span
                    key={emotionData.emoji}
                    initial={{ scale: 0, rotate: -30 }}
                    animate={{ scale: 1, rotate: 0 }}
                    transition={{ type: 'spring', stiffness: 300, damping: 15, delay: 0.2 }}
                    className="text-5xl"
                  >
                    {emotionData.emoji}
                  </motion.span>
                </div>
              </div>
            </div>

            {/* Label + confiance */}
            <div className="text-center mb-5">
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3 }}
                className={`text-2xl font-display font-bold ${colors?.text || 'text-white'}`}
              >
                {emotionData.emotion_fr}
              </motion.p>
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.4 }}
                className="text-sm text-gray-400 mt-1"
              >
                Confiance : <span className="font-mono font-bold text-white">{confidencePercent}%</span>
              </motion.p>
            </div>

            {/* Détail de tous les scores */}
            {emotionData.all_scores && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
                className="space-y-2"
              >
                <p className="text-xs text-gray-500 uppercase tracking-wider font-semibold mb-2">
                  Répartition complète
                </p>
                {Object.entries(emotionData.all_scores)
                  .sort(([, a], [, b]) => b - a)
                  .map(([emotion, score], i) => {
                    const info = {
                      sadness: { fr: 'Tristesse', emoji: '😢' },
                      joy: { fr: 'Joie', emoji: '😊' },
                      love: { fr: 'Amour', emoji: '🥰' },
                      anger: { fr: 'Colère', emoji: '😠' },
                      fear: { fr: 'Anxiété', emoji: '😰' },
                      surprise: { fr: 'Surprise', emoji: '😮' },
                    }[emotion] || { fr: emotion, emoji: '❓' };

                    const percent = Math.round(score * 100);
                    const isTop = emotion === emotionData.emotion;

                    return (
                      <motion.div
                        key={emotion}
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.5 + i * 0.06 }}
                        className={`flex items-center gap-2 px-3 py-1.5 rounded-lg ${
                          isTop ? 'bg-white/10 ring-1 ring-white/20' : 'bg-white/5'
                        }`}
                      >
                        <span className="text-sm">{info.emoji}</span>
                        <span className="text-xs text-gray-300 w-16">{info.fr}</span>
                        <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${percent}%` }}
                            transition={{ duration: 0.6, delay: 0.6 + i * 0.06 }}
                            className={`h-full rounded-full ${isTop ? 'bg-mystic-500' : 'bg-white/30'}`}
                          />
                        </div>
                        <span className={`text-xs font-mono w-10 text-right ${
                          isTop ? 'text-white font-bold' : 'text-gray-500'
                        }`}>
                          {percent}%
                        </span>
                      </motion.div>
                    );
                  })}
              </motion.div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

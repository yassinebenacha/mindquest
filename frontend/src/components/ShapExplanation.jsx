/**
 * MindQuest — Composant ShapExplanation
 * Visualise les contributions SHAP des tokens à la prédiction d'émotion.
 * Affiche les mots influents avec des barres colorées et une explication textuelle.
 */

import { motion } from 'framer-motion';

// Couleurs des émotions pour les barres
const EMOTION_COLORS = {
  sadness: { positive: '#60a5fa', negative: '#3b82f6' },
  joy: { positive: '#fbbf24', negative: '#f59e0b' },
  love: { positive: '#f472b6', negative: '#ec4899' },
  anger: { positive: '#ef4444', negative: '#dc2626' },
  fear: { positive: '#a78bfa', negative: '#8b5cf6' },
  surprise: { positive: '#34d399', negative: '#10b981' },
};

/**
 * Barre de contribution d'un token
 */
function TokenBar({ token, contribution, maxContribution, emotion, index }) {
  const colors = EMOTION_COLORS[emotion] || { positive: '#8040ff', negative: '#6a1bff' };
  const isPositive = contribution > 0;
  const absContribution = Math.abs(contribution);
  const percentage = maxContribution > 0 ? (absContribution / maxContribution) * 100 : 0;

  return (
    <motion.div
      initial={{ opacity: 0, x: isPositive ? -20 : 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.08, duration: 0.4 }}
      className="flex items-center gap-3 py-1.5"
    >
      {/* Token */}
      <div className="w-24 text-right">
        <span className={`text-sm font-mono px-2 py-0.5 rounded ${
          isPositive ? 'bg-green-500/10 text-green-400' : 'bg-red-500/10 text-red-400'
        }`}>
          {token}
        </span>
      </div>

      {/* Barre */}
      <div className="flex-1 flex items-center">
        {/* Zone négative */}
        <div className="w-1/2 flex justify-end">
          {!isPositive && (
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${percentage}%` }}
              transition={{ delay: index * 0.08 + 0.2, duration: 0.5, ease: 'easeOut' }}
              className="h-5 rounded-l-md"
              style={{ backgroundColor: colors.negative, opacity: 0.7 }}
            />
          )}
        </div>

        {/* Ligne centrale */}
        <div className="w-px h-7 bg-white/20 flex-shrink-0" />

        {/* Zone positive */}
        <div className="w-1/2 flex justify-start">
          {isPositive && (
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${percentage}%` }}
              transition={{ delay: index * 0.08 + 0.2, duration: 0.5, ease: 'easeOut' }}
              className="h-5 rounded-r-md"
              style={{ backgroundColor: colors.positive, opacity: 0.7 }}
            />
          )}
        </div>
      </div>

      {/* Valeur */}
      <div className="w-16 text-right">
        <span className={`text-xs font-mono ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
          {isPositive ? '+' : ''}{contribution.toFixed(3)}
        </span>
      </div>
    </motion.div>
  );
}

/**
 * Composant ShapExplanation
 * @param {Object} props
 * @param {Object} props.explanation — Données d'explication SHAP
 */
export default function ShapExplanation({ explanation }) {
  if (!explanation) return null;

  const {
    text,
    predicted_emotion,
    confidence,
    token_contributions = [],
    explanation_text,
  } = explanation;

  // Trouver la contribution maximale pour normaliser les barres
  const maxContribution = Math.max(
    ...token_contributions.map((t) => Math.abs(t.contribution)),
    0.001
  );

  // Émojis pour les émotions
  const emotionEmojis = {
    sadness: '😢',
    joy: '😊',
    love: '❤️',
    anger: '😠',
    fear: '😰',
    surprise: '😮',
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="card-glass p-6 space-y-5"
    >
      {/* En-tête */}
      <div className="flex items-center justify-between">
        <h3 className="font-display text-lg text-white flex items-center gap-2">
          <span className="text-2xl">🔍</span>
          Explication de l'IA
        </h3>
        <span className="text-xs bg-mystic-500/20 text-mystic-300 px-3 py-1 rounded-full border border-mystic-500/30">
          SHAP Analysis
        </span>
      </div>

      {/* Résumé de la prédiction */}
      <div className="bg-white/5 rounded-xl p-4 border border-white/10">
        <div className="flex items-center gap-4">
          <div className="text-4xl">
            {emotionEmojis[predicted_emotion] || '❓'}
          </div>
          <div className="flex-1">
            <p className="text-sm text-gray-400">Émotion détectée</p>
            <p className="text-lg font-semibold text-white capitalize">
              {predicted_emotion}
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-400">Confiance</p>
            <p className="text-lg font-bold text-mystic-300">
              {(confidence * 100).toFixed(1)}%
            </p>
          </div>
        </div>

        {/* Barre de confiance */}
        <div className="mt-3 xp-bar">
          <motion.div
            className="xp-bar-fill"
            initial={{ width: 0 }}
            animate={{ width: `${confidence * 100}%` }}
            transition={{ duration: 1, ease: 'easeOut' }}
          />
        </div>
      </div>

      {/* Texte analysé */}
      <div className="bg-white/5 rounded-xl p-4 border border-white/10">
        <p className="text-xs text-gray-400 mb-2">📝 Texte analysé</p>
        <p className="text-sm text-gray-200 italic">"{text}"</p>
      </div>

      {/* Contributions des tokens */}
      {token_contributions.length > 0 && (
        <div>
          <div className="flex items-center justify-between mb-3">
            <p className="text-xs text-gray-400 uppercase tracking-wider font-semibold">
              ⚖️ Influence des mots
            </p>
            <div className="flex items-center gap-4 text-xs text-gray-500">
              <span className="flex items-center gap-1">
                <span className="w-3 h-2 bg-red-400/50 rounded" /> Affaiblit
              </span>
              <span className="flex items-center gap-1">
                <span className="w-3 h-2 bg-green-400/50 rounded" /> Renforce
              </span>
            </div>
          </div>

          <div className="bg-white/5 rounded-xl p-4 border border-white/10">
            {token_contributions.map((tc, i) => (
              <TokenBar
                key={`${tc.token}-${i}`}
                token={tc.token}
                contribution={tc.contribution}
                maxContribution={maxContribution}
                emotion={predicted_emotion}
                index={i}
              />
            ))}
          </div>
        </div>
      )}

      {/* Explication en langage naturel */}
      {explanation_text && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="bg-gradient-to-r from-mystic-900/30 to-mystic-800/20 rounded-xl p-4 
            border border-mystic-700/30"
        >
          <p className="text-xs text-mystic-400 mb-2">💡 En clair</p>
          <p className="text-sm text-gray-200 leading-relaxed">{explanation_text}</p>
        </motion.div>
      )}
    </motion.div>
  );
}

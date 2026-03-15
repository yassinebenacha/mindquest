/**
 * MindQuest — Composant EmotionRadar
 * Graphique radar affichant les 6 émotions avec leurs scores.
 * Utilise Recharts pour le graphique et Framer Motion pour les animations.
 */

import { motion } from 'framer-motion';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';

// Mapping des émotions vers des labels français et des couleurs
const EMOTION_CONFIG = {
  sadness: { label: 'Tristesse', emoji: '😢', color: '#60a5fa' },
  joy: { label: 'Joie', emoji: '😊', color: '#fbbf24' },
  love: { label: 'Amour', emoji: '❤️', color: '#f472b6' },
  anger: { label: 'Colère', emoji: '😠', color: '#ef4444' },
  fear: { label: 'Peur', emoji: '😰', color: '#a78bfa' },
  surprise: { label: 'Surprise', emoji: '😮', color: '#34d399' },
};

/**
 * Tooltip personnalisé pour le radar
 */
function CustomTooltip({ active, payload }) {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    return (
      <div className="card-glass px-4 py-2 text-sm">
        <p className="font-semibold text-white">
          {data.emoji} {data.label}
        </p>
        <p className="text-mystic-300">
          Score : {(data.score * 100).toFixed(1)}%
        </p>
      </div>
    );
  }
  return null;
}

/**
 * Composant EmotionRadar
 * @param {Object} props
 * @param {Array} props.emotions — Liste des émotions [{emotion, score}]
 * @param {string} props.dominantEmotion — Émotion dominante
 */
export default function EmotionRadar({ emotions = [], dominantEmotion = null }) {
  // Préparer les données pour Recharts
  const chartData = emotions.map((e) => {
    const config = EMOTION_CONFIG[e.emotion] || { label: e.emotion, emoji: '❓', color: '#888' };
    return {
      label: config.label,
      emoji: config.emoji,
      score: e.score,
      fullMark: 1,
    };
  });

  // Si pas de données, afficher un placeholder
  if (chartData.length === 0) {
    const defaultData = Object.entries(EMOTION_CONFIG).map(([, config]) => ({
      label: config.label,
      emoji: config.emoji,
      score: 0,
      fullMark: 1,
    }));
    chartData.push(...defaultData);
  }

  const dominantConfig = dominantEmotion ? EMOTION_CONFIG[dominantEmotion] : null;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6, ease: 'easeOut' }}
      className="card-glass p-6"
    >
      {/* En-tête */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-display text-white flex items-center gap-2">
          <span className="text-2xl">🎭</span>
          Radar Émotionnel
        </h3>
        {dominantConfig && (
          <motion.div
            initial={{ x: 20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            className="emotion-badge bg-mystic-500/30 text-mystic-200"
          >
            {dominantConfig.emoji} {dominantConfig.label}
          </motion.div>
        )}
      </div>

      {/* Graphique Radar */}
      <div className="w-full h-64">
        <ResponsiveContainer>
          <RadarChart data={chartData} cx="50%" cy="50%" outerRadius="75%">
            <PolarGrid
              stroke="rgba(255,255,255,0.1)"
              gridType="polygon"
            />
            <PolarAngleAxis
              dataKey="label"
              tick={{ fill: '#9898b8', fontSize: 12, fontFamily: 'Inter' }}
            />
            <PolarRadiusAxis
              angle={30}
              domain={[0, 1]}
              tick={false}
              axisLine={false}
            />
            <Radar
              name="Émotions"
              dataKey="score"
              stroke="#8040ff"
              fill="#8040ff"
              fillOpacity={0.3}
              strokeWidth={2}
              dot={{ fill: '#8040ff', strokeWidth: 2, r: 4 }}
              animationDuration={1000}
              animationEasing="ease-out"
            />
            <Tooltip content={<CustomTooltip />} />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      {/* Légende des émotions */}
      <div className="grid grid-cols-3 gap-2 mt-4">
        {emotions.map((e, i) => {
          const config = EMOTION_CONFIG[e.emotion] || { label: e.emotion, emoji: '❓', color: '#888' };
          const isDominant = e.emotion === dominantEmotion;
          return (
            <motion.div
              key={e.emotion}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className={`flex items-center gap-2 text-xs p-1.5 rounded-lg ${
                isDominant ? 'bg-mystic-500/20 ring-1 ring-mystic-400' : 'bg-white/5'
              }`}
            >
              <span>{config.emoji}</span>
              <span className="text-gray-300 truncate">{config.label}</span>
              <span className={`ml-auto font-mono ${isDominant ? 'text-mystic-300 font-bold' : 'text-gray-500'}`}>
                {(e.score * 100).toFixed(0)}%
              </span>
            </motion.div>
          );
        })}
      </div>
    </motion.div>
  );
}

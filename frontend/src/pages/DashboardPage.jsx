/**
 * MindQuest — Page Dashboard
 * Tableau de bord avec statistiques du joueur, historique des émotions,
 * et progression dans les quêtes.
 */

import { useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

// Données de démo pour le tableau de bord
const DEMO_EMOTION_HISTORY = [
  { time: 'Lun', joy: 0.7, sadness: 0.2, anger: 0.1, fear: 0.15, love: 0.3, surprise: 0.05 },
  { time: 'Mar', joy: 0.5, sadness: 0.4, anger: 0.2, fear: 0.3, love: 0.2, surprise: 0.1 },
  { time: 'Mer', joy: 0.6, sadness: 0.3, anger: 0.15, fear: 0.2, love: 0.4, surprise: 0.15 },
  { time: 'Jeu', joy: 0.8, sadness: 0.1, anger: 0.05, fear: 0.1, love: 0.5, surprise: 0.2 },
  { time: 'Ven', joy: 0.75, sadness: 0.15, anger: 0.1, fear: 0.12, love: 0.45, surprise: 0.3 },
  { time: 'Sam', joy: 0.85, sadness: 0.1, anger: 0.05, fear: 0.08, love: 0.6, surprise: 0.25 },
  { time: 'Dim', joy: 0.9, sadness: 0.08, anger: 0.03, fear: 0.05, love: 0.7, surprise: 0.15 },
];

const QUEST_CATEGORIES = [
  { name: 'Respiration', value: 3, color: '#60a5fa' },
  { name: 'Méditation', value: 5, color: '#a78bfa' },
  { name: 'Journal', value: 4, color: '#fbbf24' },
  { name: 'Mouvement', value: 2, color: '#34d399' },
  { name: 'Social', value: 3, color: '#f472b6' },
  { name: 'Gratitude', value: 6, color: '#fb923c' },
];

// Carte de statistique
function StatCard({ icon, label, value, subtext, color, delay }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.4 }}
      className="card-glass p-5"
    >
      <div className="flex items-center justify-between mb-3">
        <span className="text-3xl">{icon}</span>
        <span className={`text-2xl font-bold ${color}`}>{value}</span>
      </div>
      <p className="text-sm text-white font-medium">{label}</p>
      {subtext && <p className="text-xs text-gray-500 mt-1">{subtext}</p>}
    </motion.div>
  );
}

// Tooltip personnalisé pour les graphiques
function CustomTooltip({ active, payload, label }) {
  if (active && payload && payload.length) {
    return (
      <div className="card-glass px-4 py-3 text-xs">
        <p className="font-semibold text-white mb-2">{label}</p>
        {payload.map((entry, index) => (
          <p key={index} style={{ color: entry.color }} className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: entry.color }} />
            {entry.name}: {(entry.value * 100).toFixed(0)}%
          </p>
        ))}
      </div>
    );
  }
  return null;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const [timeRange, setTimeRange] = useState('week');

  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <header className="border-b border-white/10 bg-white/5 backdrop-blur-md px-6 py-4 flex items-center justify-between sticky top-0 z-50">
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
            <h1 className="font-display text-xl text-white">Tableau de Bord</h1>
            <p className="text-xs text-gray-500">Ton parcours émotionnel</p>
          </div>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => navigate('/game')}
          className="btn-magic text-sm px-4 py-2 flex items-center gap-2"
        >
          ⚔️ Jouer
        </motion.button>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 space-y-8">
        {/* Cartes de stats */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard icon="🏆" label="Quêtes Complétées" value="23" subtext="Cette semaine : +5" color="text-yellow-400" delay={0.1} />
          <StatCard icon="⭐" label="Niveau" value="7" subtext="450/700 XP" color="text-mystic-300" delay={0.2} />
          <StatCard icon="🔥" label="Série Active" value="12j" subtext="Record : 15 jours" color="text-ember-400" delay={0.3} />
          <StatCard icon="😊" label="Humeur Moyenne" value="78%" subtext="↗ +12% cette semaine" color="text-green-400" delay={0.4} />
        </div>

        {/* Graphique d'émotions dans le temps */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="card-glass p-6"
        >
          <div className="flex items-center justify-between mb-6">
            <h2 className="font-display text-lg text-white flex items-center gap-2">
              <span>📈</span> Évolution Émotionnelle
            </h2>
            <div className="flex gap-2">
              {['week', 'month', 'year'].map((range) => (
                <button
                  key={range}
                  onClick={() => setTimeRange(range)}
                  className={`px-3 py-1 text-xs rounded-full transition-all ${
                    timeRange === range
                      ? 'bg-mystic-500/30 text-mystic-300 border border-mystic-500/30'
                      : 'text-gray-500 hover:text-gray-300 border border-transparent'
                  }`}
                >
                  {range === 'week' ? 'Semaine' : range === 'month' ? 'Mois' : 'Année'}
                </button>
              ))}
            </div>
          </div>

          <div className="h-64">
            <ResponsiveContainer>
              <AreaChart data={DEMO_EMOTION_HISTORY}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="time" tick={{ fill: '#9898b8', fontSize: 12 }} />
                <YAxis domain={[0, 1]} tick={{ fill: '#9898b8', fontSize: 12 }} />
                <Tooltip content={<CustomTooltip />} />
                <Area type="monotone" dataKey="joy" name="Joie" stackId="1" stroke="#fbbf24" fill="#fbbf24" fillOpacity={0.3} />
                <Area type="monotone" dataKey="love" name="Amour" stackId="2" stroke="#f472b6" fill="#f472b6" fillOpacity={0.2} />
                <Area type="monotone" dataKey="sadness" name="Tristesse" stackId="3" stroke="#60a5fa" fill="#60a5fa" fillOpacity={0.15} />
                <Area type="monotone" dataKey="fear" name="Peur" stackId="4" stroke="#a78bfa" fill="#a78bfa" fillOpacity={0.1} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Ligne du bas : Pie chart + Achievements */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Répartition des quêtes */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="card-glass p-6"
          >
            <h2 className="font-display text-lg text-white mb-6 flex items-center gap-2">
              <span>🗡️</span> Quêtes par Catégorie
            </h2>
            <div className="h-64 flex items-center justify-center">
              <ResponsiveContainer>
                <PieChart>
                  <Pie
                    data={QUEST_CATEGORIES}
                    cx="50%"
                    cy="50%"
                    outerRadius={90}
                    innerRadius={50}
                    paddingAngle={3}
                    dataKey="value"
                    animationDuration={1000}
                  >
                    {QUEST_CATEGORIES.map((entry, index) => (
                      <Cell key={index} fill={entry.color} opacity={0.8} />
                    ))}
                  </Pie>
                  <Tooltip
                    content={({ active, payload }) => {
                      if (active && payload && payload.length) {
                        return (
                          <div className="card-glass px-3 py-2 text-xs">
                            <p className="text-white">{payload[0].name}: {payload[0].value} quêtes</p>
                          </div>
                        );
                      }
                      return null;
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="grid grid-cols-3 gap-2 mt-4">
              {QUEST_CATEGORIES.map((cat) => (
                <div key={cat.name} className="flex items-center gap-2 text-xs">
                  <span className="w-3 h-3 rounded-full" style={{ backgroundColor: cat.color }} />
                  <span className="text-gray-400">{cat.name}</span>
                  <span className="text-white font-mono ml-auto">{cat.value}</span>
                </div>
              ))}
            </div>
          </motion.div>

          {/* Succès / Achievements */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.7 }}
            className="card-glass p-6"
          >
            <h2 className="font-display text-lg text-white mb-6 flex items-center gap-2">
              <span>🏅</span> Succès Débloqués
            </h2>
            <div className="space-y-3">
              {[
                { icon: '🌟', title: 'Premier Pas', desc: 'Commencer ta première quête', unlocked: true },
                { icon: '🧘', title: 'Maître Zen', desc: 'Compléter 5 quêtes de méditation', unlocked: true },
                { icon: '📝', title: 'Chroniqueur', desc: 'Écrire dans ton journal 7 jours de suite', unlocked: true },
                { icon: '🔥', title: 'Flamme Éternelle', desc: 'Maintenir une série de 10 jours', unlocked: true },
                { icon: '🏰', title: 'Conquérant', desc: 'Atteindre le niveau 10', unlocked: false },
                { icon: '🌈', title: 'Arc-en-Ciel', desc: 'Expérimenter les 6 émotions', unlocked: false },
                { icon: '💎', title: 'Diamant', desc: 'Compléter 50 quêtes', unlocked: false },
              ].map((achievement, i) => (
                <motion.div
                  key={achievement.title}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.8 + i * 0.05 }}
                  className={`flex items-center gap-3 p-3 rounded-lg ${
                    achievement.unlocked
                      ? 'bg-yellow-500/5 border border-yellow-500/20'
                      : 'bg-white/3 border border-white/5 opacity-50'
                  }`}
                >
                  <span className={`text-2xl ${achievement.unlocked ? '' : 'grayscale'}`}>
                    {achievement.icon}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className={`text-sm font-medium ${achievement.unlocked ? 'text-white' : 'text-gray-500'}`}>
                      {achievement.title}
                    </p>
                    <p className="text-xs text-gray-500 truncate">{achievement.desc}</p>
                  </div>
                  {achievement.unlocked ? (
                    <span className="text-green-400 text-sm">✓</span>
                  ) : (
                    <span className="text-gray-600 text-sm">🔒</span>
                  )}
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </main>
    </div>
  );
}

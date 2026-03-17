/**
 * MindQuest — DoctorDashboard
 * Dashboard médecin avec timeline émotions, nuage SHAP, gauge bien-être, stats quêtes.
 */

import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const EMOTION_COLORS = {
  joy: '#FFD700',
  sadness: '#6B8AFF',
  anger: '#FF4444',
  fear: '#FF8F00',
  love: '#FF69B4',
  surprise: '#00E5FF',
};

const EMOTION_LABELS = {
  joy: 'Joie', sadness: 'Tristesse', anger: 'Colère',
  fear: 'Peur', love: 'Amour', surprise: 'Surprise',
};

// ============================================
// Gauge de bien-être (SVG animé)
// ============================================
function WellbeingGauge({ score }) {
  const radius = 70;
  const circumference = Math.PI * radius; // demi-cercle
  const offset = circumference - (score / 100) * circumference;

  const color = score >= 70 ? '#10B981' : score >= 40 ? '#F59E0B' : '#EF4444';
  const label = score >= 70 ? 'Bon' : score >= 40 ? 'Moyen' : 'À surveiller';

  return (
    <div className="flex flex-col items-center">
      <svg width="180" height="110" viewBox="0 0 180 110">
        {/* Fond */}
        <path
          d="M 10 100 A 70 70 0 0 1 170 100"
          fill="none"
          stroke="rgba(255,255,255,0.1)"
          strokeWidth="12"
          strokeLinecap="round"
        />
        {/* Progression */}
        <motion.path
          d="M 10 100 A 70 70 0 0 1 170 100"
          fill="none"
          stroke={color}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.5, ease: 'easeOut' }}
        />
        {/* Score */}
        <text x="90" y="85" textAnchor="middle" className="font-display" fill="white" fontSize="28" fontWeight="bold">
          {score}
        </text>
        <text x="90" y="102" textAnchor="middle" fill={color} fontSize="11">
          {label}
        </text>
      </svg>
    </div>
  );
}

// ============================================
// Nuage de mots SHAP
// ============================================
function ShapWordCloud({ insights }) {
  // Agréger tous les mots de toutes les insights
  const wordMap = {};
  for (const insight of insights) {
    for (const w of insight.top_words || []) {
      const key = w.word.toLowerCase();
      if (!wordMap[key]) {
        wordMap[key] = { word: w.word, weight: 0, count: 0, direction: w.direction };
      }
      wordMap[key].weight += w.weight;
      wordMap[key].count++;
    }
  }

  const words = Object.values(wordMap).sort((a, b) => b.weight - a.weight).slice(0, 15);
  const maxWeight = Math.max(...words.map((w) => w.weight), 0.01);

  if (words.length === 0) {
    return (
      <p className="text-sm text-gray-500 text-center py-6 italic">
        Pas encore de données SHAP. Utilise le chat pour générer des analyses !
      </p>
    );
  }

  return (
    <div className="flex flex-wrap gap-2 justify-center py-2">
      {words.map((w, i) => {
        const size = 0.7 + (w.weight / maxWeight) * 0.8;
        const isPositive = w.direction === 'positive';
        return (
          <motion.span
            key={i}
            initial={{ opacity: 0, scale: 0 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: i * 0.05 }}
            style={{ fontSize: `${size}rem` }}
            className={`px-2 py-1 rounded-lg border ${
              isPositive
                ? 'bg-green-500/10 border-green-500/30 text-green-300'
                : 'bg-red-500/10 border-red-500/30 text-red-300'
            }`}
          >
            {w.word}
          </motion.span>
        );
      })}
    </div>
  );
}

// ============================================
// Composant DoctorDashboard
// ============================================
export default function DoctorDashboard({ onSwitchView = null }) {
  const [playerId, setPlayerId] = useState('default');
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchReport = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/api/report/${playerId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setReport(data);
    } catch (e) {
      console.error('Erreur rapport:', e);
      setError('Impossible de charger le rapport. Vérifiez le serveur.');
    } finally {
      setLoading(false);
    }
  }, [playerId]);

  useEffect(() => {
    fetchReport();
  }, [fetchReport]);

  // Préparer les données pour le graphique timeline
  const timelineData = (report?.timeline || []).map((t, i) => ({
    index: i + 1,
    emotion: t.emotion,
    confidence: Math.round(t.confidence * 100),
    label: EMOTION_LABELS[t.emotion] || t.emotion,
    time: t.timestamp ? new Date(t.timestamp).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) : `#${i+1}`,
  }));

  // Données pie chart émotions
  const emotionPieData = Object.entries(report?.emotion_counts || {}).map(([em, count]) => ({
    name: EMOTION_LABELS[em] || em,
    value: count,
    color: EMOTION_COLORS[em] || '#888',
  }));

  return (
    <div className="min-h-screen p-4 sm:p-6 max-w-7xl mx-auto" id="doctor-dashboard">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="font-display text-2xl text-white flex items-center gap-2">
            <span className="text-3xl">🏥</span>
            Dashboard Professionnel
          </h1>
          <p className="text-sm text-gray-400 mt-1">
            Suivi émotionnel et explicabilité SHAP — Joueur : <span className="text-mystic-300">{playerId}</span>
          </p>
        </div>
        <div className="flex gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={fetchReport}
            className="px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-sm text-gray-300 hover:bg-white/10 transition-all"
          >
            🔄 Actualiser
          </motion.button>
          {onSwitchView && (
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onSwitchView}
              className="btn-magic px-4 py-2 text-sm"
            >
              🎮 Vue Joueur
            </motion.button>
          )}
        </div>
      </div>

      {/* Erreur */}
      {error && (
        <div className="card-glass p-4 mb-4 border-red-500/30">
          <p className="text-sm text-red-400">⚠️ {error}</p>
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div className="text-center py-16">
          <div className="w-12 h-12 rounded-full border-4 border-mystic-500/30 border-t-mystic-500 animate-spin mx-auto mb-4" />
          <p className="text-sm text-gray-400">Chargement du rapport...</p>
        </div>
      )}

      {!loading && report && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Score de bien-être */}
          <div className="card-glass p-5 text-center">
            <h3 className="font-display text-sm text-gray-400 mb-3">🧘 Score de Bien-être</h3>
            <WellbeingGauge score={report.wellbeing_score} />
            <p className="text-xs text-gray-500 mt-2">
              Basé sur {report.timeline?.length || 0} sessions
            </p>
          </div>

          {/* Stats rapides */}
          <div className="card-glass p-5">
            <h3 className="font-display text-sm text-gray-400 mb-4">📊 Statistiques Quêtes</h3>
            <div className="grid grid-cols-2 gap-3">
              <StatCard label="Sessions" value={report.timeline?.length || 0} icon="📝" />
              <StatCard label="Quêtes terminées" value={report.quests_stats?.completed || 0} icon="✅" />
              <StatCard label="Quêtes total" value={report.quests_stats?.total || 0} icon="🗡️" />
              <StatCard
                label="Taux complétion"
                value={`${report.quests_stats?.total > 0 ? Math.round((report.quests_stats.completed / report.quests_stats.total) * 100) : 0}%`}
                icon="🎯"
              />
            </div>
          </div>

          {/* Répartition émotions (Pie) */}
          <div className="card-glass p-5">
            <h3 className="font-display text-sm text-gray-400 mb-3">🎭 Répartition des Émotions</h3>
            {emotionPieData.length > 0 ? (
              <ResponsiveContainer width="100%" height={180}>
                <PieChart>
                  <Pie
                    data={emotionPieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={40}
                    outerRadius={65}
                    paddingAngle={3}
                    dataKey="value"
                  >
                    {emotionPieData.map((entry, i) => (
                      <Cell key={i} fill={entry.color} />
                    ))}
                  </Pie>
                  <Legend
                    verticalAlign="bottom"
                    iconSize={8}
                    fontSize={11}
                    formatter={(value) => <span className="text-xs text-gray-400">{value}</span>}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-sm text-gray-500 text-center py-6 italic">Pas de données</p>
            )}
          </div>

          {/* Timeline émotions (LineChart) — pleine largeur */}
          <div className="lg:col-span-2 card-glass p-5">
            <h3 className="font-display text-sm text-gray-400 mb-3">📈 Timeline Émotionnelle</h3>
            {timelineData.length > 0 ? (
              <ResponsiveContainer width="100%" height={220}>
                <LineChart data={timelineData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <XAxis dataKey="time" tick={{ fontSize: 10, fill: '#9CA3AF' }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: '#9CA3AF' }} />
                  <Tooltip
                    contentStyle={{
                      background: 'rgba(15,15,30,0.95)',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: 8,
                      fontSize: 12,
                    }}
                    formatter={(value, name) => [`${value}%`, 'Confiance']}
                    labelStyle={{ color: '#9CA3AF' }}
                  />
                  <Line
                    type="monotone"
                    dataKey="confidence"
                    stroke="#8B5CF6"
                    strokeWidth={2}
                    dot={{ r: 4, fill: '#8B5CF6' }}
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-sm text-gray-500 text-center py-10 italic">
                Pas encore de timeline. Les données apparaîtront après les premières sessions.
              </p>
            )}
          </div>

          {/* SHAP Word Cloud */}
          <div className="card-glass p-5">
            <h3 className="font-display text-sm text-gray-400 mb-3">🔍 SHAP — Mots Influents</h3>
            <ShapWordCloud insights={report.shap_insights || []} />
            <p className="text-xs text-gray-600 mt-3 text-center italic">
              🟢 Renforce la prédiction &nbsp;|&nbsp; 🔴 Contre la prédiction
            </p>
          </div>

          {/* Insights SHAP détaillés */}
          <div className="lg:col-span-3 card-glass p-5">
            <h3 className="font-display text-sm text-gray-400 mb-3">📋 Analyses SHAP Récentes</h3>
            {(report.shap_insights || []).length > 0 ? (
              <div className="space-y-3">
                {report.shap_insights.map((insight, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.1 }}
                    className="p-3 rounded-lg bg-white/3 border border-white/5"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <p className="text-sm text-gray-300 italic">"{insight.text}"</p>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-mystic-500/20 text-mystic-300 ml-2 whitespace-nowrap">
                        {EMOTION_LABELS[insight.emotion] || insight.emotion}
                      </span>
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {(insight.top_words || []).map((w, j) => (
                        <span
                          key={j}
                          className={`text-xs px-2 py-0.5 rounded border ${
                            w.direction === 'positive'
                              ? 'bg-green-500/10 border-green-500/20 text-green-400'
                              : 'bg-red-500/10 border-red-500/20 text-red-400'
                          }`}
                        >
                          {w.word} ({(w.weight * 100).toFixed(0)}%)
                        </span>
                      ))}
                    </div>
                  </motion.div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500 text-center py-6 italic">
                Aucune analyse SHAP disponible. Les insights apparaîtront après les sessions.
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

/**
 * Mini carte de statistique
 */
function StatCard({ label, value, icon }) {
  return (
    <div className="p-3 rounded-lg bg-white/3 border border-white/5 text-center">
      <p className="text-xl mb-1">{icon}</p>
      <motion.p
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ type: 'spring' }}
        className="text-lg font-bold text-white"
      >
        {value}
      </motion.p>
      <p className="text-xs text-gray-500">{label}</p>
    </div>
  );
}

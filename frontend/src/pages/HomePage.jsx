/**
 * MindQuest — Page d'Accueil
 * Landing page RPG avec animations, présentation du jeu, et CTA.
 */

import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

// Particules de fond
function Particles() {
  const particles = Array.from({ length: 20 }, (_, i) => ({
    id: i,
    left: `${Math.random() * 100}%`,
    delay: Math.random() * 8,
    duration: 8 + Math.random() * 12,
    size: 2 + Math.random() * 4,
  }));

  return (
    <div className="particles">
      {particles.map((p) => (
        <div
          key={p.id}
          className="particle"
          style={{
            left: p.left,
            width: `${p.size}px`,
            height: `${p.size}px`,
            animationDelay: `${p.delay}s`,
            animationDuration: `${p.duration}s`,
          }}
        />
      ))}
    </div>
  );
}

// Carte de fonctionnalité
function FeatureCard({ icon, title, description, delay }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.5 }}
      whileHover={{ y: -5, transition: { duration: 0.2 } }}
      className="card-glass p-6 text-center group"
    >
      <div className="text-4xl mb-4 group-hover:animate-float">{icon}</div>
      <h3 className="font-display text-lg text-white mb-2">{title}</h3>
      <p className="text-sm text-gray-400 leading-relaxed">{description}</p>
    </motion.div>
  );
}

export default function HomePage() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen relative overflow-hidden">
      <Particles />

      {/* Contenu principal */}
      <div className="relative z-10">
        {/* Hero Section */}
        <section className="min-h-screen flex flex-col items-center justify-center px-4">
          {/* Logo / Titre */}
          <motion.div
            initial={{ opacity: 0, y: -30, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ duration: 0.8, ease: 'easeOut' }}
            className="text-center mb-8"
          >
            <div className="text-7xl mb-6 animate-float">🏰</div>
            <h1 className="text-5xl md:text-7xl font-display font-bold text-gradient mb-4">
              MindQuest
            </h1>
            <p className="text-xl md:text-2xl font-display text-mystic-300 text-shadow-glow">
              Le RPG Thérapeutique
            </p>
          </motion.div>

          {/* Description */}
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4, duration: 0.6 }}
            className="text-gray-400 text-center max-w-xl mx-auto mb-10 leading-relaxed"
          >
            Explore tes émotions à travers des quêtes épiques. 
            Notre IA compagne détecte ce que tu ressens et te propose des aventures 
            thérapeutiques personnalisées basées sur les sciences cognitives.
          </motion.p>

          {/* CTA */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6, duration: 0.5 }}
            className="flex flex-col sm:flex-row gap-4"
          >
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => navigate('/game')}
              className="btn-magic text-lg px-10 py-4 flex items-center gap-2 animate-glow"
              id="start-adventure-btn"
            >
              ⚔️ Commencer l'Aventure
            </motion.button>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => navigate('/dashboard')}
              className="px-10 py-4 rounded-xl text-lg font-semibold text-mystic-300 
                border-2 border-mystic-500/30 hover:border-mystic-500/60 hover:bg-mystic-500/10
                transition-all flex items-center gap-2"
              id="dashboard-btn"
            >
              📊 Tableau de Bord
            </motion.button>
          </motion.div>

          {/* Scroll indicator */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 1.2 }}
            className="absolute bottom-8 left-1/2 -translate-x-1/2"
          >
            <motion.div
              animate={{ y: [0, 8, 0] }}
              transition={{ duration: 2, repeat: Infinity }}
              className="text-gray-500 text-sm flex flex-col items-center gap-2"
            >
              <span>Découvrir</span>
              <span>▼</span>
            </motion.div>
          </motion.div>
        </section>

        {/* Features Section */}
        <section className="py-20 px-4 max-w-6xl mx-auto">
          <motion.h2
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="text-3xl font-display text-center text-white mb-12"
          >
            ✨ Comment Ça Marche
          </motion.h2>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <FeatureCard
              icon="🎭"
              title="Détection d'Émotions"
              description="Notre IA analyse tes messages et détecte tes émotions en temps réel grâce au NLP."
              delay={0.1}
            />
            <FeatureCard
              icon="🗡️"
              title="Quêtes Adaptatives"
              description="Des quêtes thérapeutiques personnalisées sont générées selon ton état émotionnel."
              delay={0.2}
            />
            <FeatureCard
              icon="📚"
              title="Base de Connaissances"
              description="Un moteur RAG puise dans des techniques CBT validées scientifiquement."
              delay={0.3}
            />
            <FeatureCard
              icon="🔍"
              title="IA Explicable"
              description="SHAP t'explique pourquoi l'IA a détecté chaque émotion. Transparence totale."
              delay={0.4}
            />
          </div>
        </section>

        {/* Tech Section */}
        <section className="py-16 px-4 max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="card-glass p-8 text-center"
          >
            <h2 className="text-2xl font-display text-white mb-6">🛡️ Technologies</h2>
            <div className="flex flex-wrap justify-center gap-3">
              {[
                'FastAPI', 'React', 'DistilBERT', 'Gemini AI',
                'LangChain', 'Qdrant', 'SHAP', 'TailwindCSS',
                'Framer Motion', 'Docker',
              ].map((tech) => (
                <span
                  key={tech}
                  className="px-4 py-2 bg-mystic-900/40 rounded-full text-sm text-mystic-300 
                    border border-mystic-700/30 hover:border-mystic-500/50 transition-all"
                >
                  {tech}
                </span>
              ))}
            </div>
            <p className="text-sm text-gray-500 mt-6">
              Game4Health Hackathon — iSMAGi, Rabat 🇲🇦
            </p>
          </motion.div>
        </section>

        {/* Footer */}
        <footer className="py-8 text-center text-gray-600 text-sm border-t border-white/5">
          <p>MindQuest © 2026 — Construit avec ❤️ pour le bien-être mental</p>
        </footer>
      </div>
    </div>
  );
}

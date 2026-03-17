/**
 * MindQuest — OnboardingScreen
 * Écran d'accueil immersif : animation d'intro 3s puis redirection vers le jeu.
 */

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

export default function OnboardingScreen() {
  const navigate = useNavigate();
  const [phase, setPhase] = useState(0); // 0=logo, 1=message, 2=fade-out

  useEffect(() => {
    const t1 = setTimeout(() => setPhase(1), 1200);
    const t2 = setTimeout(() => setPhase(2), 3500);
    const t3 = setTimeout(() => navigate('/game'), 4500);
    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); };
  }, [navigate]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center overflow-hidden"
      style={{ background: '#0a0a1a' }}
    >
      {/* Étoiles de fond */}
      <div className="stars-container">
        {Array.from({ length: 40 }, (_, i) => (
          <div
            key={i}
            className="star"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDuration: `${2 + Math.random() * 3}s`,
              animationDelay: `${Math.random() * 2}s`,
            }}
          />
        ))}
      </div>

      {/* Brume */}
      <div className="mist-overlay" />

      <AnimatePresence>
        {phase < 2 && (
          <motion.div
            exit={{ opacity: 0, scale: 0.9 }}
            transition={{ duration: 0.8 }}
            className="text-center relative z-10 px-6"
          >
            {/* Logo / Icône */}
            <motion.div
              initial={{ scale: 0, rotate: -20 }}
              animate={{ scale: 1, rotate: 0 }}
              transition={{ type: 'spring', stiffness: 100, damping: 12 }}
              className="mb-6"
            >
              <div className="w-28 h-28 mx-auto rounded-full bg-gradient-to-br from-violet-600 to-emerald-500 flex items-center justify-center glow-purple">
                <span className="text-6xl">🏰</span>
              </div>
            </motion.div>

            {/* Titre */}
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5, duration: 0.8 }}
              className="font-display text-5xl sm:text-6xl text-gradient mb-3"
            >
              MindQuest
            </motion.h1>

            <motion.div
              initial={{ width: 0 }}
              animate={{ width: '8rem' }}
              transition={{ delay: 0.8, duration: 0.6 }}
              className="h-0.5 bg-gradient-to-r from-transparent via-violet-500 to-transparent mx-auto mb-5"
            />

            {/* Message */}
            <AnimatePresence>
              {phase >= 1 && (
                <motion.div
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.8 }}
                >
                  <p className="text-lg sm:text-xl text-gray-300 font-light mb-2">
                    Bienvenue, <span className="text-violet-400 font-semibold">Héros</span>.
                  </p>
                  <p className="text-sm text-gray-500 italic">
                    Comment te sens-tu aujourd'hui ?
                  </p>

                  {/* Orbes flottantes */}
                  <div className="flex justify-center gap-4 mt-6">
                    {['😊', '😢', '😠', '😰', '❤️', '😮'].map((emoji, i) => (
                      <motion.div
                        key={i}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 + i * 0.1 }}
                        className="w-10 h-10 rounded-full bg-white/5 border border-white/10 flex items-center justify-center text-lg animate-float"
                        style={{ animationDelay: `${i * 0.3}s` }}
                      >
                        {emoji}
                      </motion.div>
                    ))}
                  </div>

                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 1 }}
                    className="mt-6"
                  >
                    <div className="flex items-center justify-center gap-2 text-xs text-gray-600">
                      <div className="w-8 h-0.5 bg-gray-800 rounded" />
                      <span>chargement de ton aventure</span>
                      <div className="w-8 h-0.5 bg-gray-800 rounded" />
                    </div>
                    <div className="mt-2 w-40 mx-auto h-1 bg-white/5 rounded-full overflow-hidden">
                      <motion.div
                        className="h-full bg-gradient-to-r from-violet-600 to-emerald-500 rounded-full"
                        initial={{ width: '0%' }}
                        animate={{ width: '100%' }}
                        transition={{ duration: 2.5, ease: 'linear' }}
                      />
                    </div>
                  </motion.div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

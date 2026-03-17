/**
 * MindQuest — Application Principale
 * Routes : / (onboarding) → /game (joueur) → /doctor (médecin)
 * Fond avec particules et étoiles.
 */

import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import OnboardingScreen from './components/OnboardingScreen';
import GameInterface from './components/GameInterface';
import DoctorDashboard from './components/DoctorDashboard';
import { useNavigate } from 'react-router-dom';

// Particules de fond
function ParticleBackground() {
  return (
    <>
      {/* Brume */}
      <div className="mist-overlay" />

      {/* Étoiles */}
      <div className="stars-container">
        {Array.from({ length: 30 }, (_, i) => (
          <div
            key={`star-${i}`}
            className="star"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDuration: `${2 + Math.random() * 4}s`,
              animationDelay: `${Math.random() * 3}s`,
            }}
          />
        ))}
      </div>

      {/* Particules montantes */}
      <div className="particles-container">
        {Array.from({ length: 20 }, (_, i) => {
          const sizes = ['particle-sm', 'particle-md', 'particle-lg'];
          const size = sizes[i % 3];
          return (
            <div
              key={`p-${i}`}
              className={`particle ${size}`}
              style={{
                left: `${Math.random() * 100}%`,
                animationDuration: `${8 + Math.random() * 12}s`,
                animationDelay: `${Math.random() * 8}s`,
              }}
            />
          );
        })}
      </div>
    </>
  );
}

// Wrapper pour DoctorDashboard avec navigation
function DoctorPage() {
  const navigate = useNavigate();
  return <DoctorDashboard onSwitchView={() => navigate('/game')} />;
}

export default function App() {
  return (
    <Router>
      <ParticleBackground />
      <div className="relative z-10">
        <AnimatePresence mode="wait">
          <Routes>
            <Route path="/" element={<OnboardingScreen />} />
            <Route path="/game" element={<GameInterface />} />
            <Route path="/doctor" element={<DoctorPage />} />
          </Routes>
        </AnimatePresence>
      </div>
    </Router>
  );
}

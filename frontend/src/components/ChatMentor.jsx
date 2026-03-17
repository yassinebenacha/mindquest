/**
 * MindQuest — Composant ChatMentor
 * Interface de chat RPG avec le mentor Sage.
 * Historique scrollable, bulles de dialogue, indicateur de réflexion.
 */

import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Bulle de message chat
 */
function ChatBubble({ message, isUser }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.3 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-3`}
    >
      {/* Avatar du mentor */}
      {!isUser && (
        <div className="w-9 h-9 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
          flex items-center justify-center text-lg mr-2 flex-shrink-0 mt-1 border border-mystic-400/40">
          🧙
        </div>
      )}

      <div
        className={`max-w-[80%] px-4 py-3 rounded-2xl text-sm leading-relaxed ${
          isUser
            ? 'bg-mystic-600/30 text-white rounded-br-sm border border-mystic-500/20'
            : 'bg-white/10 text-gray-200 rounded-bl-sm border border-white/10'
        }`}
      >
        <p className="whitespace-pre-wrap">{message.content}</p>

        {/* Badge technique CBT utilisée */}
        {message.technique && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="mt-2 pt-2 border-t border-white/10 flex items-center gap-1.5"
          >
            <span className="text-xs text-mystic-400">📖</span>
            <span className="text-xs text-mystic-400 italic">{message.technique}</span>
          </motion.div>
        )}
      </div>

      {/* Avatar du joueur */}
      {isUser && (
        <div className="w-9 h-9 rounded-full bg-gradient-to-br from-ember-500 to-ember-700 
          flex items-center justify-center text-lg ml-2 flex-shrink-0 mt-1 border border-ember-400/40">
          ⚔️
        </div>
      )}
    </motion.div>
  );
}

/**
 * Indicateur "Sage réfléchit..."
 */
function ThinkingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className="flex items-center gap-2 mb-3"
    >
      <div className="w-9 h-9 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
        flex items-center justify-center text-lg border border-mystic-400/40">
        🧙
      </div>
      <div className="bg-white/10 border border-white/10 rounded-2xl rounded-bl-sm px-4 py-3 flex items-center gap-2">
        <span className="text-sm text-mystic-300 italic">Sage réfléchit</span>
        <div className="flex gap-1">
          {[0, 1, 2].map((i) => (
            <motion.div
              key={i}
              animate={{ opacity: [0.3, 1, 0.3], y: [0, -4, 0] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: i * 0.2 }}
              className="w-1.5 h-1.5 bg-mystic-400 rounded-full"
            />
          ))}
        </div>
      </div>
    </motion.div>
  );
}

/**
 * Composant ChatMentor
 * @param {Object} props
 * @param {string} props.currentEmotion — Émotion actuelle détectée (ex: "fear")
 * @param {Function} props.onEmotionChange — Callback quand l'émotion change
 */
export default function ChatMentor({ currentEmotion = 'joy', onEmotionChange = null }) {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: '🛡️ Salut, brave aventurier ! Je suis Sage, ton mentor dans cette quête intérieure. Dis-moi comment tu te sens aujourd\'hui, et nous trouverons ensemble le chemin qui te convient. ✨',
      technique: null,
    },
  ]);
  const [input, setInput] = useState('');
  const [isThinking, setIsThinking] = useState(false);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll vers le bas quand un nouveau message arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isThinking]);

  /**
   * Envoyer un message au mentor
   */
  const handleSend = useCallback(async () => {
    const text = input.trim();
    if (!text || isThinking) return;

    // Ajouter le message utilisateur
    const userMessage = { role: 'user', content: text, technique: null };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsThinking(true);

    try {
      // Préparer l'historique (les 10 derniers messages)
      const history = [...messages, userMessage]
        .slice(-10)
        .map((m) => ({ role: m.role, content: m.content }));

      // Appeler /api/chat/mentor
      const response = await fetch(`${API_BASE}/api/chat/mentor`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          emotion: currentEmotion,
          history,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const data = await response.json();

      // Ajouter la réponse de Sage
      const sageMessage = {
        role: 'assistant',
        content: data.reply,
        technique: data.technique_used || null,
      };
      setMessages((prev) => [...prev, sageMessage]);
    } catch (error) {
      console.error('Erreur chat mentor:', error);
      const errorMessage = {
        role: 'assistant',
        content: '🛡️ Le lien magique est perturbé, aventurier... Vérifie que le serveur tourne sur localhost:8000 et réessaie ! ✨',
        technique: null,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsThinking(false);
    }
  }, [input, isThinking, messages, currentEmotion]);

  /**
   * Gérer la touche Enter
   */
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Suggestions de messages
  const suggestions = [
    'Je me sens stressé en ce moment 😰',
    'Je suis triste et je ne sais pas pourquoi 😢',
    'J\'ai besoin de calme 🧘',
    'Je suis en colère 😠',
  ];

  return (
    <div className="card-glass flex flex-col h-full min-h-[500px] max-h-[700px]" id="chat-mentor">
      {/* Header */}
      <div className="px-5 py-3 border-b border-white/10 flex items-center gap-3">
        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
          flex items-center justify-center text-xl border-2 border-mystic-400/50 animate-glow">
          🧙
        </div>
        <div>
          <h3 className="font-display text-white text-sm font-semibold">Sage, le Mentor</h3>
          <p className="text-xs text-green-400 flex items-center gap-1">
            <span className="w-1.5 h-1.5 bg-green-400 rounded-full inline-block" />
            En ligne — guidé par la sagesse CBT
          </p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-1 custom-scrollbar">
        <AnimatePresence>
          {messages.map((msg, i) => (
            <ChatBubble key={i} message={msg} isUser={msg.role === 'user'} />
          ))}
        </AnimatePresence>

        {isThinking && <ThinkingIndicator />}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggestions (si peu de messages) */}
      {messages.length <= 2 && (
        <div className="px-4 pb-2 flex flex-wrap gap-2">
          {suggestions.map((s, i) => (
            <motion.button
              key={i}
              initial={{ opacity: 0, y: 5 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              onClick={() => { setInput(s); inputRef.current?.focus(); }}
              className="text-xs px-3 py-1.5 rounded-full bg-white/5 text-gray-400 
                border border-white/10 hover:bg-white/10 hover:text-white transition-all"
            >
              {s}
            </motion.button>
          ))}
        </div>
      )}

      {/* Zone de saisie */}
      <div className="p-3 border-t border-white/10">
        <div className="flex gap-2">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Parle à Sage..."
            rows={1}
            className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 
              text-sm text-white placeholder:text-gray-500 resize-none
              focus:outline-none focus:border-mystic-500/50 focus:ring-1 focus:ring-mystic-500/30
              transition-colors"
            disabled={isThinking}
          />
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={handleSend}
            disabled={!input.trim() || isThinking}
            className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-mystic-600 to-mystic-700 
              text-white text-sm font-medium hover:from-mystic-500 hover:to-mystic-600
              disabled:opacity-40 disabled:cursor-not-allowed transition-all
              flex items-center gap-1"
          >
            <span>✨</span>
            <span className="hidden sm:inline">Envoyer</span>
          </motion.button>
        </div>
      </div>
    </div>
  );
}

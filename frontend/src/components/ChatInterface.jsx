/**
 * MindQuest — Composant ChatInterface
 * Interface de chat RPG avec bulles animées, indicateur de frappe,
 * et affichage du compagnon IA "Sage".
 */

import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

/**
 * Bulle de message individuelle
 */
function ChatBubble({ message, isUser }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.3, ease: 'easeOut' }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      {/* Avatar compagnon */}
      {!isUser && (
        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
          flex items-center justify-center mr-3 flex-shrink-0 shadow-lg glow-purple text-lg">
          🧙
        </div>
      )}

      <div
        className={`max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed ${
          isUser
            ? 'bg-gradient-to-r from-mystic-600 to-mystic-500 text-white rounded-br-md shadow-lg'
            : 'bg-white/10 text-gray-200 rounded-bl-md backdrop-blur-sm border border-white/10'
        }`}
      >
        {!isUser && (
          <p className="text-xs text-mystic-400 font-display mb-1">Sage, le Compagnon</p>
        )}
        <p className="whitespace-pre-wrap">{message.content}</p>
        <p className="text-[10px] text-gray-500 mt-1.5 text-right">
          {new Date(message.timestamp || Date.now()).toLocaleTimeString('fr-FR', {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </p>
      </div>

      {/* Avatar joueur */}
      {isUser && (
        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-ember-400 to-ember-600 
          flex items-center justify-center ml-3 flex-shrink-0 shadow-lg text-lg">
          ⚔️
        </div>
      )}
    </motion.div>
  );
}

/**
 * Indicateur de frappe en cours
 */
function TypingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className="flex items-center gap-3 mb-4"
    >
      <div className="w-10 h-10 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
        flex items-center justify-center flex-shrink-0 animate-pulse-slow text-lg">
        🧙
      </div>
      <div className="bg-white/10 rounded-2xl rounded-bl-md px-4 py-3 backdrop-blur-sm border border-white/10">
        <div className="flex gap-1.5">
          {[0, 1, 2].map((i) => (
            <motion.div
              key={i}
              className="w-2 h-2 bg-mystic-400 rounded-full"
              animate={{ y: [0, -6, 0] }}
              transition={{
                duration: 0.6,
                repeat: Infinity,
                delay: i * 0.15,
              }}
            />
          ))}
        </div>
      </div>
    </motion.div>
  );
}

/**
 * Composant ChatInterface
 * @param {Object} props
 * @param {Function} props.onSendMessage — Callback pour envoyer un message
 * @param {Array} props.messages — Historique des messages
 * @param {boolean} props.isLoading — Si le compagnon est en train de répondre
 */
export default function ChatInterface({ onSendMessage, messages = [], isLoading = false }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll vers le bas
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Envoyer le message
  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;

    onSendMessage(trimmed);
    setInput('');
    inputRef.current?.focus();
  };

  // Envoyer avec Entrée
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="card-glass flex flex-col h-full overflow-hidden">
      {/* En-tête du chat */}
      <div className="flex items-center gap-3 px-5 py-4 border-b border-white/10 bg-white/5">
        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-mystic-500 to-mystic-700 
          flex items-center justify-center shadow-lg animate-glow text-lg">
          🧙
        </div>
        <div>
          <h3 className="font-display text-white text-sm">Sage, le Compagnon</h3>
          <p className="text-xs text-green-400 flex items-center gap-1">
            <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse inline-block" />
            En ligne — Prêt à t'accompagner
          </p>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <span className="text-xs text-gray-500 bg-white/5 px-2 py-1 rounded-full">
            🛡️ Espace sécurisé
          </span>
        </div>
      </div>

      {/* Zone des messages */}
      <div className="flex-1 overflow-y-auto px-5 py-4 space-y-1">
        {/* Message d'accueil si vide */}
        {messages.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center py-12"
          >
            <div className="text-6xl mb-4 animate-float">🏰</div>
            <h3 className="font-display text-xl text-white mb-2">
              Bienvenue dans MindQuest
            </h3>
            <p className="text-sm text-gray-400 max-w-md mx-auto leading-relaxed">
              Je suis <span className="text-mystic-300 font-semibold">Sage</span>, ton compagnon de quête. 
              Parle-moi de comment tu te sens, et ensemble nous trouverons 
              des quêtes pour t'aider sur ton chemin. ✨
            </p>
            <div className="flex flex-wrap gap-2 justify-center mt-6">
              {[
                "Je me sens stressé aujourd'hui 😰",
                "J'ai du mal à dormir 🌙",
                "Je suis content ! 😊",
                "J'ai besoin de parler 💬",
              ].map((suggestion) => (
                <motion.button
                  key={suggestion}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => {
                    setInput(suggestion);
                    inputRef.current?.focus();
                  }}
                  className="text-xs bg-white/5 hover:bg-mystic-500/20 text-gray-300 
                    px-3 py-2 rounded-full border border-white/10 hover:border-mystic-500/30
                    transition-all"
                >
                  {suggestion}
                </motion.button>
              ))}
            </div>
          </motion.div>
        )}

        {/* Messages */}
        <AnimatePresence mode="popLayout">
          {messages.map((msg, i) => (
            <ChatBubble
              key={i}
              message={msg}
              isUser={msg.role === 'user'}
            />
          ))}
        </AnimatePresence>

        {/* Indicateur de frappe */}
        <AnimatePresence>
          {isLoading && <TypingIndicator />}
        </AnimatePresence>

        <div ref={messagesEndRef} />
      </div>

      {/* Zone de saisie */}
      <div className="px-4 py-3 border-t border-white/10 bg-white/5">
        <div className="flex items-end gap-3">
          <div className="flex-1 relative">
            <textarea
              ref={inputRef}
              id="chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Parle-moi de comment tu te sens..."
              rows={1}
              className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 pr-12
                text-sm text-white placeholder-gray-500 resize-none
                focus:outline-none focus:ring-2 focus:ring-mystic-500/50 focus:border-mystic-500/50
                transition-all"
              style={{ maxHeight: '100px' }}
            />
          </div>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className={`p-3 rounded-xl transition-all flex-shrink-0 ${
              input.trim() && !isLoading
                ? 'btn-magic'
                : 'bg-white/5 text-gray-500 cursor-not-allowed'
            }`}
          >
            {isLoading ? (
              <span className="animate-spin inline-block">⏳</span>
            ) : (
              <span>🚀</span>
            )}
          </motion.button>
        </div>
        <p className="text-[10px] text-gray-600 mt-2 text-center">
          Espace confidentiel et bienveillant • Appuie sur Entrée pour envoyer
        </p>
      </div>
    </div>
  );
}

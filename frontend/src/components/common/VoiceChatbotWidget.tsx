import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  Mic,
  Square,
  Send,
  X,
  Volume2,
  VolumeX,
  Bot,
  Wand2,
  CheckCircle2,
  Minimize2
} from 'lucide-react';
import { ApiService } from '../../services/api';
import { useTheme } from '../../contexts/ThemeContext';
import { useLanguage } from '../../contexts/LanguageContext';
import { useVoiceRecorder, VoiceRecordingPayload } from '../../hooks/useVoiceRecorder';

interface UIAction {
  type: 'SET_THEME' | 'SET_LANGUAGE' | 'NAVIGATE' | 'RUN_ANOMALY_SCAN' | string;
  value: string;
  label?: string;
}

interface ChatMessage {
  sender: 'user' | 'ai';
  text: string;
  inputMode?: 'text' | 'voice';
  actions?: UIAction[];
  provider?: string;
}

export const VoiceChatbotWidget: React.FC = () => {
  const navigate = useNavigate();
  const { theme, setTheme } = useTheme();
  const { language, setLanguage, t } = useLanguage();

  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    setMessages((prev) => {
      if (prev.length === 0) {
        return [{ sender: 'ai', text: t('ai.chat.welcome'), provider: 'Google Gemini' }];
      }
      return prev;
    });
  }, [t]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isOpen]);

  const speakText = useCallback(
    (text: string, targetLang: 'es' | 'en') => {
      if (!ttsEnabled || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
      try {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = targetLang === 'en' ? 'en-US' : 'es-ES';
        utterance.rate = 1.02;
        window.speechSynthesis.speak(utterance);
      } catch {
        // Optional TTS
      }
    },
    [ttsEnabled]
  );

  const executeUIActions = useCallback(
    (actions: UIAction[], mode: 'text' | 'voice'): 'es' | 'en' => {
      let effectiveLang: 'es' | 'en' = language;
      const src = mode === 'voice' ? 'voice' : 'chatbot';

      for (const act of actions || []) {
        if (act.type === 'SET_THEME' && (act.value === 'dark' || act.value === 'light')) {
          setTheme(act.value, src);
        } else if (act.type === 'SET_LANGUAGE' && (act.value === 'es' || act.value === 'en')) {
          setLanguage(act.value, src);
          effectiveLang = act.value;
        } else if (act.type === 'NAVIGATE' && act.value.startsWith('/')) {
          navigate(act.value);
        } else if (act.type === 'RUN_ANOMALY_SCAN') {
          navigate('/ai-assistant?scan=1');
        }
      }
      return effectiveLang;
    },
    [language, navigate, setLanguage, setTheme]
  );

  const handleVoiceComplete = useCallback(
    async (payload: VoiceRecordingPayload) => {
      setSending(true);
      try {
        const res = await ApiService.sendVoiceCommand(
          payload.audioBase64,
          payload.mimeType,
          language,
          theme,
          payload.fallbackTranscript
        );
        const actions: UIAction[] = res.ui_actions || [];
        const nextLang = executeUIActions(actions, 'voice');

        setMessages((prev) => [
          ...prev,
          {
            sender: 'user',
            text: res.query || (language === 'en' ? '[Voice command]' : '[Comando de voz]'),
            inputMode: 'voice'
          },
          {
            sender: 'ai',
            text: res.answer,
            actions,
            provider: res.provider || 'Google Gemini Audio'
          }
        ]);

        const toSpeak = res.spoken_summary || res.answer;
        if (toSpeak) speakText(toSpeak, nextLang);
      } catch {
        setMessages((prev) => [
          ...prev,
          {
            sender: 'ai',
            text:
              language === 'en'
                ? 'Could not process voice audio right now. Check connection and try again.'
                : 'No se pudo procesar el audio en este momento. Verifica la conexión e intenta de nuevo.'
          }
        ]);
      } finally {
        setSending(false);
      }
    },
    [executeUIActions, language, speakText, theme]
  );

  const { isRecording, seconds, error: voiceError, clearError, toggleRecording } = useVoiceRecorder({
    language,
    onComplete: handleVoiceComplete
  });

  const sendMessage = async (textToSend: string, mode: 'text' | 'voice' = 'text') => {
    const clean = textToSend.trim();
    if (!clean || sending) return;

    clearError();
    setMessages((prev) => [...prev, { sender: 'user', text: clean, inputMode: mode }]);
    setInput('');
    setSending(true);

    try {
      const res = await ApiService.queryAIAssistant(clean, 'UI_COMMAND', language, mode, theme);
      const actions: UIAction[] = res.ui_actions || [];
      const nextLang = executeUIActions(actions, mode);

      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: res.answer,
          actions,
          provider: res.provider || 'Google Gemini'
        }
      ]);

      const toSpeak = res.spoken_summary || res.answer;
      if (toSpeak) {
        speakText(toSpeak, nextLang);
      }
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text:
            language === 'en'
              ? 'Could not reach the Gemini backend right now. Check your connection or sign in again.'
              : 'No se pudo conectar con el servicio Gemini en este momento. Verifica tu conexión o sesión.'
        }
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input, 'text');
  };

  const quickCommands = [
    { label: t('ai.widget.quick_dark'), cmd: language === 'en' ? 'Dark mode' : 'Modo oscuro' },
    { label: t('ai.widget.quick_light'), cmd: language === 'en' ? 'Light mode' : 'Modo claro' },
    { label: t('ai.widget.quick_en'), cmd: 'Cambia a inglés' },
    { label: t('ai.widget.quick_es'), cmd: 'Switch to Spanish' },
    { label: t('ai.widget.quick_audit'), cmd: language === 'en' ? 'Go to Audit' : 'Ir a auditoría' }
  ];

  const fmtSeconds = `0:${String(seconds).padStart(2, '0')}`;

  return (
    <div className="fixed bottom-5 right-5 z-50">
      {!isOpen ? (
        <button
          onClick={() => setIsOpen(true)}
          title={t('ai.widget.title')}
          className="keep-white group flex items-center gap-2.5 px-4 py-3 rounded-full bg-gradient-to-r from-purple-600 via-indigo-600 to-cyan-600 hover:from-purple-500 hover:to-cyan-500 text-white shadow-2xl shadow-purple-600/30 transition-all hover:scale-105"
        >
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-300 opacity-75" />
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-white" />
          </span>
          <Sparkles className="w-4 h-4" />
          <span className="text-xs font-bold tracking-wide">{t('ai.widget.title')}</span>
          <Mic className="w-3.5 h-3.5 opacity-90" />
        </button>
      ) : (
        <div className="w-[375px] max-w-[calc(100vw-2rem)] h-[530px] max-h-[82vh] bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
          {/* Header */}
          <div className="keep-white px-4 py-3 bg-gradient-to-r from-purple-700 via-indigo-700 to-cyan-700 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-white/15 flex items-center justify-center">
                <Bot className="w-4 h-4 text-white" />
              </div>
              <div>
                <h4 className="text-xs font-bold text-white leading-tight">{t('ai.widget.title')}</h4>
                <p className="text-[10px] text-cyan-100">{t('ai.widget.subtitle')}</p>
              </div>
            </div>
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => setTtsEnabled((v) => !v)}
                title={ttsEnabled ? t('ai.chat.tts_on') : t('ai.chat.tts_off')}
                className="p-1.5 rounded-lg hover:bg-white/15 text-white transition"
              >
                {ttsEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4 opacity-70" />}
              </button>
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="p-1.5 rounded-lg hover:bg-white/15 text-white transition"
              >
                <Minimize2 className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="p-1.5 rounded-lg hover:bg-white/15 text-white transition"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Quick Command Chips */}
          <div className="px-3 py-2 border-b border-slate-800 bg-slate-950/60 flex flex-wrap gap-1.5">
            {quickCommands.map((qc) => (
              <button
                key={qc.label}
                type="button"
                onClick={() => sendMessage(qc.cmd, 'text')}
                disabled={sending || isRecording}
                className="px-2 py-1 rounded-md text-[10px] font-medium bg-slate-800 hover:bg-purple-500/20 text-slate-300 hover:text-purple-300 border border-slate-700 transition flex items-center gap-1"
              >
                <Wand2 className="w-2.5 h-2.5 text-purple-400" />
                <span>{qc.label}</span>
              </button>
            ))}
          </div>

          {/* Messages */}
          <div className="flex-1 p-3 overflow-y-auto space-y-3">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex flex-col ${m.sender === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div
                  className={`max-w-[88%] px-3 py-2.5 rounded-2xl text-xs leading-relaxed ${
                    m.sender === 'user'
                      ? 'keep-white bg-cyan-600 text-white rounded-tr-none'
                      : 'bg-slate-950 text-slate-200 border border-slate-800 rounded-tl-none'
                  }`}
                >
                  {m.inputMode === 'voice' && (
                    <span className="inline-flex items-center gap-1 text-[9px] uppercase tracking-wider opacity-85 mb-1">
                      <Mic className="w-2.5 h-2.5" /> {language === 'en' ? 'Voice' : 'Voz'}
                    </span>
                  )}
                  <p className="whitespace-pre-line">{m.text}</p>

                  {m.actions && m.actions.length > 0 && (
                    <div className="mt-2 pt-2 border-t border-slate-800/80 flex flex-wrap gap-1">
                      {m.actions.map((act, aIdx) => (
                        <span
                          key={aIdx}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30"
                        >
                          <CheckCircle2 className="w-2.5 h-2.5" />
                          {act.label || `${act.type}: ${act.value}`}
                        </span>
                      ))}
                    </div>
                  )}

                  {m.provider && m.sender === 'ai' && (
                    <div className="mt-1.5 text-[9px] text-slate-500 flex items-center gap-1">
                      <Sparkles className="w-2.5 h-2.5 text-purple-400" />
                      <span>{m.provider}</span>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {sending && (
              <div className="text-[11px] text-slate-400 italic px-2">{t('ai.chat.thinking')}</div>
            )}
            {isRecording && (
              <div className="px-3 py-2 rounded-xl bg-rose-500/10 border border-rose-500/40 text-rose-400 text-xs flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-rose-500 animate-ping" />
                  <span className="font-semibold">
                    {language === 'en'
                      ? `Recording ${fmtSeconds} — speak and press Stop`
                      : `Grabando ${fmtSeconds} — habla y pulsa Detener`}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={toggleRecording}
                  className="keep-white px-2 py-0.5 rounded bg-rose-600 text-white text-[10px] font-bold"
                >
                  {language === 'en' ? 'Send' : 'Enviar'}
                </button>
              </div>
            )}
            {voiceError && (
              <div className="px-3 py-1.5 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-400 text-[11px]">
                {voiceError}
              </div>
            )}
            <div ref={endRef} />
          </div>

          {/* Input + Universal Microphone */}
          <form onSubmit={handleSubmit} className="p-2.5 border-t border-slate-800 bg-slate-950/80 flex items-center gap-1.5">
            <button
              type="button"
              onClick={toggleRecording}
              disabled={sending}
              title={isRecording ? t('ai.chat.mic_stop') : t('ai.chat.mic_start')}
              className={`px-2.5 py-2 rounded-xl transition flex-shrink-0 flex items-center gap-1.5 text-xs font-semibold ${
                isRecording
                  ? 'keep-white bg-rose-600 text-white animate-pulse shadow-lg shadow-rose-600/30'
                  : 'bg-slate-800 hover:bg-slate-700 text-cyan-400 border border-slate-700'
              }`}
            >
              {isRecording ? (
                <>
                  <Square className="w-3.5 h-3.5 fill-current" />
                  <span className="font-mono text-[11px]">{fmtSeconds}</span>
                </>
              ) : (
                <Mic className="w-4 h-4" />
              )}
            </button>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={isRecording}
              placeholder={
                isRecording
                  ? language === 'en'
                    ? 'Listening... click red button to send'
                    : 'Escuchando... pulsa el botón rojo para enviar'
                  : t('ai.chat.placeholder')
              }
              className="flex-1 bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-purple-500"
            />
            <button
              type="submit"
              disabled={sending || isRecording || !input.trim()}
              className="keep-white p-2 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white disabled:opacity-50 transition"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
};

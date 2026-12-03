import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  Sparkles,
  Bot,
  Send,
  ShieldAlert,
  BookOpen,
  CheckCircle,
  Mic,
  Square,
  Volume2,
  VolumeX,
  Wand2,
  CheckCircle2,
  Cpu
} from 'lucide-react';
import { ApiService } from '../services/api';
import { useTheme } from '../contexts/ThemeContext';
import { useLanguage } from '../contexts/LanguageContext';
import { useVoiceRecorder, VoiceRecordingPayload } from '../hooks/useVoiceRecorder';

interface UIAction {
  type: string;
  value: string;
  label?: string;
}

interface ChatMessage {
  sender: 'user' | 'ai';
  text: string;
  citations?: string[];
  actions?: UIAction[];
  provider?: string;
  inputMode?: 'text' | 'voice';
}

export const AIAssistant: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { theme, setTheme } = useTheme();
  const { language, setLanguage, t } = useLanguage();
  const isEn = language === 'en';

  const [activeTab, setActiveTab] = useState<'ASSISTANT' | 'ANOMALIES'>('ASSISTANT');
  const [aiStatus, setAiStatus] = useState<any>(null);

  // Anomaly scanner state
  const [windowDays, setWindowDays] = useState<number>(30);
  const [scanning, setScanning] = useState(false);
  const [anomalyData, setAnomalyData] = useState<any>(null);

  // Chat + Voice state
  const [query, setQuery] = useState('');
  const [asking, setAsking] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const chatEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    ApiService.getAIStatus()
      .then((res) => setAiStatus(res))
      .catch(() => {});
  }, []);

  useEffect(() => {
    setMessages((prev) => {
      if (prev.length === 0) {
        return [{ sender: 'ai', text: t('ai.chat.welcome'), provider: 'Google Gemini' }];
      }
      return prev;
    });
  }, [t]);

  const handleScanAnomalies = useCallback(async () => {
    setScanning(true);
    try {
      const res = await ApiService.detectAnomalies(windowDays);
      setAnomalyData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setScanning(false);
    }
  }, [windowDays]);

  useEffect(() => {
    if (searchParams.get('scan') === '1') {
      setActiveTab('ANOMALIES');
      handleScanAnomalies();
    }
  }, [searchParams, handleScanAnomalies]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, asking]);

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

  const executeActions = useCallback(
    (actions: UIAction[], mode: 'text' | 'voice'): 'es' | 'en' => {
      let targetLang: 'es' | 'en' = language;
      const src = mode === 'voice' ? 'voice' : 'chatbot';
      for (const act of actions || []) {
        if (act.type === 'SET_THEME' && (act.value === 'dark' || act.value === 'light')) {
          setTheme(act.value, src);
        } else if (act.type === 'SET_LANGUAGE' && (act.value === 'es' || act.value === 'en')) {
          setLanguage(act.value, src);
          targetLang = act.value;
        } else if (act.type === 'NAVIGATE' && act.value.startsWith('/')) {
          if (act.value !== '/ai-assistant') navigate(act.value);
        } else if (act.type === 'RUN_ANOMALY_SCAN') {
          setActiveTab('ANOMALIES');
          handleScanAnomalies();
        }
      }
      return targetLang;
    },
    [handleScanAnomalies, language, navigate, setLanguage, setTheme]
  );

  const handleVoiceComplete = useCallback(
    async (payload: VoiceRecordingPayload) => {
      setAsking(true);
      try {
        const res = await ApiService.sendVoiceCommand(
          payload.audioBase64,
          payload.mimeType,
          language,
          theme,
          payload.fallbackTranscript
        );
        const actions: UIAction[] = res.ui_actions || [];
        const effectiveLang = executeActions(actions, 'voice');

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
            citations: res.citations,
            actions,
            provider: res.provider || 'Google Gemini Audio'
          }
        ]);

        const toSpeak = res.spoken_summary || res.answer;
        if (toSpeak) speakText(toSpeak, effectiveLang);
      } catch {
        setMessages((prev) => [
          ...prev,
          {
            sender: 'ai',
            text:
              language === 'en'
                ? 'Error processing voice audio. Please try again.'
                : 'Error al procesar el audio de voz. Intenta nuevamente.'
          }
        ]);
      } finally {
        setAsking(false);
      }
    },
    [executeActions, language, speakText, theme]
  );

  const { isRecording, seconds, error: voiceError, clearError, toggleRecording } = useVoiceRecorder({
    language,
    onComplete: handleVoiceComplete
  });

  const submitQuery = async (textToSend: string, mode: 'text' | 'voice' = 'text') => {
    const clean = textToSend.trim();
    if (!clean || asking) return;

    clearError();
    setMessages((prev) => [...prev, { sender: 'user', text: clean, inputMode: mode }]);
    setQuery('');
    setAsking(true);

    try {
      const res = await ApiService.queryAIAssistant(clean, 'GENERAL', language, mode, theme);
      const actions: UIAction[] = res.ui_actions || [];
      const effectiveLang = executeActions(actions, mode);

      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: res.answer,
          citations: res.citations,
          actions,
          provider: res.provider
        }
      ]);

      const toSpeak = res.spoken_summary || res.answer;
      if (toSpeak) speakText(toSpeak, effectiveLang);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: isEn
            ? 'Error querying the Gemini AI service. Please try again.'
            : 'Error al consultar el servicio de IA Gemini. Intenta nuevamente.'
        }
      ]);
    } finally {
      setAsking(false);
    }
  };

  const handleSendQuery = (e: React.FormEvent) => {
    e.preventDefault();
    submitQuery(query, 'text');
  };

  const quickChips = [
    { label: t('ai.widget.quick_dark'), cmd: isEn ? 'Dark mode' : 'Modo oscuro' },
    { label: t('ai.widget.quick_light'), cmd: isEn ? 'Light mode' : 'Modo claro' },
    { label: t('ai.widget.quick_en'), cmd: 'Cambia a inglés' },
    { label: t('ai.widget.quick_es'), cmd: 'Switch to Spanish' },
    { label: t('ai.widget.quick_audit'), cmd: isEn ? 'Go to Audit' : 'Ir a auditoría' },
    {
      label: isEn ? 'Explain ISO 27001 controls' : 'Explicar controles ISO 27001',
      cmd: isEn ? 'Explain ISO 27001 controls in JML' : '¿Qué controles ISO 27001 implementa la plataforma?'
    }
  ];

  const fmtSeconds = `0:${String(seconds).padStart(2, '0')}`;

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      {/* Header Banner */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <div className="keep-white w-12 h-12 rounded-xl bg-gradient-to-tr from-purple-600 to-cyan-500 flex items-center justify-center text-white shadow-lg shadow-purple-600/20 flex-shrink-0">
            <Sparkles className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white tracking-tight">{t('ai.title')}</h2>
            <p className="text-xs text-slate-400 mt-1">{t('ai.subtitle')}</p>
            <p className="text-[11px] text-emerald-400 mt-2 font-medium">{t('ai.guardrail')}</p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-[11px] flex items-center gap-2">
            <Cpu className="w-3.5 h-3.5 text-purple-400" />
            <span className="text-slate-400">{isEn ? 'Engine:' : 'Motor:'}</span>
            <span className="font-semibold text-cyan-400">
              {aiStatus?.ai_provider || 'Google Gemini'} ({aiStatus?.gemini_model || 'gemini-3.5-flash-lite'})
            </span>
          </div>
          <button
            type="button"
            onClick={() => setTtsEnabled((v) => !v)}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs text-slate-200 flex items-center gap-1.5 transition"
          >
            {ttsEnabled ? <Volume2 className="w-3.5 h-3.5 text-emerald-400" /> : <VolumeX className="w-3.5 h-3.5 text-slate-400" />}
            <span>{ttsEnabled ? 'TTS ON' : 'TTS OFF'}</span>
          </button>
        </div>
      </div>

      {/* Mode Switcher */}
      <div className="flex gap-3 border-b border-slate-800 pb-3">
        <button
          onClick={() => setActiveTab('ASSISTANT')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition flex items-center gap-2 ${
            activeTab === 'ASSISTANT'
              ? 'bg-purple-500/10 text-purple-300 border border-purple-500/30'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Bot className="w-4 h-4" />
          <span>{t('ai.tab.assistant')}</span>
        </button>
        <button
          onClick={() => setActiveTab('ANOMALIES')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition flex items-center gap-2 ${
            activeTab === 'ANOMALIES'
              ? 'bg-purple-500/10 text-purple-300 border border-purple-500/30'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <ShieldAlert className="w-4 h-4" />
          <span>{t('ai.tab.anomalies')}</span>
        </button>
      </div>

      {/* Tab 1: Anomaly Scanner */}
      {activeTab === 'ANOMALIES' && (
        <div className="space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h3 className="text-sm font-semibold text-white">{t('ai.scan.title')}</h3>
              <p className="text-xs text-slate-400 mt-1">{t('ai.scan.desc')}</p>
            </div>

            <div className="flex items-center gap-3">
              <select
                value={windowDays}
                onChange={(e) => setWindowDays(Number(e.target.value))}
                className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-200"
              >
                <option value={7}>{t('ai.scan.days7')}</option>
                <option value={30}>{t('ai.scan.days30')}</option>
                <option value={90}>{t('ai.scan.days90')}</option>
              </select>

              <button
                onClick={handleScanAnomalies}
                disabled={scanning}
                className="keep-white px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-purple-600/20 transition flex items-center gap-2 disabled:opacity-50"
              >
                {scanning ? (
                  <>
                    <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>{t('ai.scan.running')}</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>{t('ai.scan.btn')}</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {anomalyData && (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between text-xs">
                <div>
                  <span className="text-slate-400">{isEn ? 'Analysis Summary:' : 'Resumen del Análisis:'}</span>
                  <p className="text-slate-200 font-medium mt-0.5">{anomalyData.analysis_summary}</p>
                </div>
                <div className="text-right">
                  <span className="text-lg font-bold text-purple-400">{anomalyData.detected_count}</span>
                  <span className="text-[10px] text-slate-500 block">{isEn ? 'anomalies' : 'anomalías'}</span>
                </div>
              </div>

              <div className="space-y-3">
                {anomalyData.anomalies?.map((anom: any) => (
                  <div key={anom.anomaly_id} className="p-5 bg-slate-900 border border-slate-800 rounded-xl shadow-lg">
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-2.5">
                        <span className="px-2.5 py-0.5 font-mono text-[10px] font-bold bg-slate-950 text-cyan-400 border border-slate-800 rounded">
                          {anom.anomaly_id}
                        </span>
                        <h4 className="text-xs font-semibold text-slate-200">{anom.category}</h4>
                      </div>
                      <span
                        className={`px-2 py-0.5 text-[10px] font-bold rounded-full border ${
                          anom.severity === 'CRITICAL'
                            ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                            : 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                        }`}
                      >
                        {anom.severity}
                      </span>
                    </div>
                    <p className="text-xs text-slate-300 mt-2">{anom.description}</p>
                    <div className="mt-3 p-3 bg-slate-950 rounded-lg border border-slate-800/80 text-xs">
                      <span className="text-purple-300 font-semibold block mb-1">
                        {isEn ? 'Recommended Security Action:' : 'Recomendación de Seguridad:'}
                      </span>
                      <p className="text-slate-400 text-[11px]">{anom.recommended_action}</p>
                    </div>
                  </div>
                ))}

                {anomalyData.anomalies?.length === 0 && (
                  <div className="p-8 text-center text-slate-500 bg-slate-900 border border-slate-800 rounded-xl">
                    <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
                    <p className="text-xs font-medium text-slate-300">
                      {isEn
                        ? 'No anomalous patterns detected in the selected time window.'
                        : 'No se detectaron patrones anómalos en el período analizado.'}
                    </p>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Gemini Voice & Text Chatbot */}
      {activeTab === 'ASSISTANT' && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl flex flex-col h-[580px] shadow-2xl overflow-hidden">
          {/* Quick Voice/Text Command Bar */}
          <div className="px-4 py-3 border-b border-slate-800 bg-slate-950/60 flex flex-wrap items-center gap-2">
            {quickChips.map((chip) => (
              <button
                key={chip.label}
                type="button"
                onClick={() => submitQuery(chip.cmd, 'text')}
                disabled={asking || isRecording}
                className="px-2.5 py-1 rounded-lg text-[11px] font-medium bg-slate-800 hover:bg-purple-500/20 text-slate-300 hover:text-purple-300 border border-slate-700 transition flex items-center gap-1.5"
              >
                <Wand2 className="w-3 h-3 text-purple-400" />
                <span>{chip.label}</span>
              </button>
            ))}
          </div>

          {/* Chat Messages */}
          <div className="flex-1 p-6 overflow-y-auto space-y-4">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex gap-3 max-w-2xl ${m.sender === 'user' ? 'ml-auto flex-row-reverse' : ''}`}
              >
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-bold ${
                    m.sender === 'user'
                      ? 'keep-white bg-cyan-600 text-white'
                      : 'bg-purple-600/20 text-purple-300 border border-purple-500/30'
                  }`}
                >
                  {m.sender === 'user' ? t('ai.chat.you') : <Bot className="w-4 h-4" />}
                </div>

                <div
                  className={`p-4 rounded-2xl text-xs leading-relaxed ${
                    m.sender === 'user'
                      ? 'keep-white bg-cyan-600 text-white rounded-tr-none'
                      : 'bg-slate-950 text-slate-200 border border-slate-800 rounded-tl-none'
                  }`}
                >
                  {m.inputMode === 'voice' && (
                    <span className="inline-flex items-center gap-1 text-[10px] uppercase tracking-wider opacity-85 mb-1">
                      <Mic className="w-3 h-3" /> {isEn ? 'Voice Command' : 'Comando de Voz'}
                    </span>
                  )}
                  <p className="whitespace-pre-line">{m.text}</p>

                  {m.actions && m.actions.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-slate-800/80 flex flex-wrap gap-1.5 items-center">
                      <span className="text-[10px] text-slate-400">{t('ai.chat.actions_executed')}:</span>
                      {m.actions.map((act, aIdx) => (
                        <span
                          key={aIdx}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30"
                        >
                          <CheckCircle2 className="w-3 h-3" />
                          {act.label || `${act.type}: ${act.value}`}
                        </span>
                      ))}
                    </div>
                  )}

                  {m.citations && m.citations.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-slate-800/80 flex items-center gap-2 text-[10px] text-slate-400">
                      <BookOpen className="w-3 h-3 text-purple-400" />
                      <span>
                        {t('ai.chat.sources')}: {m.citations.join(' • ')}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {asking && (
              <div className="flex gap-3">
                <div className="w-8 h-8 rounded-full bg-purple-600/20 text-purple-300 border border-purple-500/30 flex items-center justify-center">
                  <Bot className="w-4 h-4 animate-spin" />
                </div>
                <div className="p-3 bg-slate-950 rounded-2xl border border-slate-800 text-xs text-slate-400 italic">
                  {t('ai.chat.thinking')}
                </div>
              </div>
            )}

            {isRecording && (
              <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/40 text-rose-400 text-xs flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-rose-500 animate-ping" />
                  <span className="font-semibold">
                    {isEn
                      ? `Recording audio (${fmtSeconds}) — speak your command and click Stop & Send`
                      : `Grabando audio (${fmtSeconds}) — dicta tu orden y pulsa Detener y Enviar`}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={toggleRecording}
                  className="keep-white px-3 py-1 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold"
                >
                  {isEn ? 'Stop & Send' : 'Detener y Enviar'}
                </button>
              </div>
            )}

            {voiceError && (
              <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs">
                {voiceError}
              </div>
            )}

            <div ref={chatEndRef} />
          </div>

          {/* Prompt + Universal Voice Input */}
          <form onSubmit={handleSendQuery} className="p-4 border-t border-slate-800 bg-slate-950/80 flex gap-2 items-center">
            <button
              type="button"
              onClick={toggleRecording}
              disabled={asking}
              title={isRecording ? t('ai.chat.mic_stop') : t('ai.chat.mic_start')}
              className={`px-3 py-2.5 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 ${
                isRecording
                  ? 'keep-white bg-rose-600 text-white animate-pulse shadow-lg shadow-rose-600/30'
                  : 'bg-slate-800 hover:bg-slate-700 text-cyan-400 border border-slate-700'
              }`}
            >
              {isRecording ? (
                <>
                  <Square className="w-3.5 h-3.5 fill-current" />
                  <span className="font-mono">{fmtSeconds}</span>
                </>
              ) : (
                <>
                  <Mic className="w-4 h-4" />
                  <span className="hidden sm:inline">{isEn ? 'Voice' : 'Voz'}</span>
                </>
              )}
            </button>

            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              disabled={isRecording}
              placeholder={
                isRecording
                  ? isEn
                    ? 'Recording... click the red Stop button to send'
                    : 'Grabando... pulsa el botón rojo para enviar'
                  : t('ai.chat.placeholder')
              }
              className="flex-1 bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
            />
            <button
              type="submit"
              disabled={asking || isRecording || !query.trim()}
              className="keep-white px-4 py-2.5 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-xl text-xs font-semibold transition disabled:opacity-50 flex items-center gap-2 shadow-md shadow-purple-600/20"
            >
              <Send className="w-3.5 h-3.5" />
              <span>{t('ai.chat.send')}</span>
            </button>
          </form>
        </div>
      )}
    </div>
  );
};

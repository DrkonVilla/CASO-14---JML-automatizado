import React, { useState } from 'react';
import {
  Sparkles,
  ShieldAlert,
  Search,
  AlertTriangle,
  Bot,
  Send,
  BookOpen,
  CheckCircle,
  HelpCircle,
  ShieldCheck
} from 'lucide-react';
import { ApiService } from '../services/api';

export const AIAssistant: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'ANOMALIES' | 'ASSISTANT'>('ANOMALIES');
  
  // Anomaly Scanner State
  const [windowDays, setWindowDays] = useState(30);
  const [scanning, setScanning] = useState(false);
  const [anomalyData, setAnomalyData] = useState<any | null>(null);

  // Q&A State
  const [query, setQuery] = useState('');
  const [asking, setAsking] = useState(false);
  const [messages, setMessages] = useState<Array<{ sender: 'user' | 'ai'; text: string; citations?: string[] }>>([
    {
      sender: 'ai',
      text: 'Hola, soy el Asistente de Ciberseguridad JML. Puedo orientarte sobre los controles ISO/IEC 27001:2022 (A.5.15, A.5.16, A.5.18), las reglas de cálculo diferencial en Movers o los procedimientos de baja segura en Leavers.',
      citations: ['ISO/IEC 27001:2022', 'Guía de Arquitectura JML Platform']
    }
  ]);

  const handleScanAnomalies = async () => {
    try {
      setScanning(true);
      const res = await ApiService.detectAnomalies(windowDays);
      setAnomalyData(res);
    } catch (err: any) {
      alert(`Error al escanear anomalías: ${err.message}`);
    } finally {
      setScanning(false);
    }
  };

  const handleSendQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || asking) return;

    const userText = query;
    setQuery('');
    setMessages((prev) => [...prev, { sender: 'user', text: userText }]);
    setAsking(true);

    try {
      const res = await ApiService.queryAIAssistant(userText);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: res.answer,
          citations: res.citations
        }
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: `Error al procesar consulta: ${err.message}`
        }
      ]);
    } finally {
      setAsking(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2.5">
          <Sparkles className="w-6 h-6 text-purple-400" />
          <span>Inteligencia Artificial Aplicada a Ciberseguridad e IAM</span>
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Detección analítica de anomalías, explicabilidad de desviaciones y asistencia operativa con salvaguardas estrictas
        </p>
      </div>

      {/* Critical Zero Trust Guardrail Alert Banner */}
      <div className="p-4 rounded-xl bg-purple-500/10 border border-purple-500/30 flex items-start gap-3">
        <ShieldCheck className="w-5 h-5 text-purple-400 flex-shrink-0 mt-0.5" />
        <div className="text-xs">
          <h3 className="font-semibold text-purple-300">Salvaguarda Crítica de Ciberseguridad y Zero Trust</h3>
          <p className="text-slate-300 mt-0.5 leading-relaxed">
            Ninguna recomendación o análisis generado por IA puede crear, modificar, retirar o elevar privilegios de forma automática.
            Todas las decisiones de aprovisionamiento se rigen estrictamente por reglas determinísticas de negocio, políticas RBAC
            aprobadas y segregación de funciones.
          </p>
        </div>
      </div>

      {/* Tab Switcher */}
      <div className="flex gap-3 border-b border-slate-800 pb-3">
        <button
          onClick={() => setActiveTab('ANOMALIES')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition flex items-center gap-2 ${
            activeTab === 'ANOMALIES'
              ? 'bg-purple-500/10 text-purple-300 border border-purple-500/30'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Search className="w-4 h-4" />
          <span>Escáner de Patrones Anómalos JML</span>
        </button>

        <button
          onClick={() => setActiveTab('ASSISTANT')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition flex items-center gap-2 ${
            activeTab === 'ASSISTANT'
              ? 'bg-purple-500/10 text-purple-300 border border-purple-500/30'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Bot className="w-4 h-4" />
          <span>Asistente Operativo y RAG ISO 27001</span>
        </button>
      </div>

      {/* Tab 1: Anomaly Scanner */}
      {activeTab === 'ANOMALIES' && (
        <div className="space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h3 className="text-sm font-semibold text-white">Análisis Heurístico de Desviaciones de Acceso</h3>
              <p className="text-xs text-slate-400 mt-1">
                Inspecciona registros de eventos de RR. HH. y aprovisionamiento en busca de acumulación de privilegios (privilege creep) o cuentas activas post-salida.
              </p>
            </div>

            <div className="flex items-center gap-3">
              <select
                value={windowDays}
                onChange={(e) => setWindowDays(Number(e.target.value))}
                className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-200"
              >
                <option value={7}>Últimos 7 días</option>
                <option value={30}>Últimos 30 días</option>
                <option value={90}>Últimos 90 días</option>
              </select>

              <button
                onClick={handleScanAnomalies}
                disabled={scanning}
                className="px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-purple-600/20 transition flex items-center gap-2 disabled:opacity-50"
              >
                {scanning ? (
                  <>
                    <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Analizando...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Iniciar Escaneo</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {anomalyData && (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between text-xs">
                <div>
                  <span className="text-slate-400">Resumen del Análisis:</span>
                  <p className="text-slate-200 font-medium mt-0.5">{anomalyData.analysis_summary}</p>
                </div>
                <div className="text-right">
                  <span className="text-lg font-bold text-purple-400">{anomalyData.detected_count}</span>
                  <span className="text-[10px] text-slate-500 block">anomalías</span>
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
                      <span className="text-purple-300 font-semibold block mb-1">Recomendación Sugerida de Seguridad:</span>
                      <p className="text-slate-400 text-[11px]">{anom.recommended_action}</p>
                    </div>
                  </div>
                ))}

                {anomalyData.anomalies?.length === 0 && (
                  <div className="p-8 text-center text-slate-500 bg-slate-900 border border-slate-800 rounded-xl">
                    <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
                    <p className="text-xs font-medium text-slate-300">No se detectaron patrones anómalos en el período analizado.</p>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Operational Q&A / RAG */}
      {activeTab === 'ASSISTANT' && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl flex flex-col h-[600px] shadow-2xl overflow-hidden">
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
                      ? 'bg-cyan-600 text-white'
                      : 'bg-purple-600/20 text-purple-300 border border-purple-500/30'
                  }`}
                >
                  {m.sender === 'user' ? 'TÚ' : <Bot className="w-4 h-4" />}
                </div>

                <div
                  className={`p-4 rounded-2xl text-xs leading-relaxed ${
                    m.sender === 'user'
                      ? 'bg-cyan-600 text-white rounded-tr-none'
                      : 'bg-slate-950 text-slate-200 border border-slate-800 rounded-tl-none'
                  }`}
                >
                  <p className="whitespace-pre-line">{m.text}</p>
                  {m.citations && m.citations.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-slate-800/80 flex items-center gap-2 text-[10px] text-slate-400">
                      <BookOpen className="w-3 h-3 text-purple-400" />
                      <span>Fuentes: {m.citations.join(' • ')}</span>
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
                  Consultando base de conocimientos y directrices de seguridad...
                </div>
              </div>
            )}
          </div>

          {/* Prompt Input */}
          <form onSubmit={handleSendQuery} className="p-4 border-t border-slate-800 bg-slate-950/80 flex gap-2">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ej. ¿Cómo aplica el playbook MOVER el principio de mínimo privilegio?"
              className="flex-1 bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
            />
            <button
              type="submit"
              disabled={asking || !query.trim()}
              className="px-4 py-2.5 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-xl text-xs font-semibold transition disabled:opacity-50 flex items-center gap-2 shadow-md shadow-purple-600/20"
            >
              <Send className="w-3.5 h-3.5" />
              <span>Preguntar</span>
            </button>
          </form>
        </div>
      )}
    </div>
  );
};


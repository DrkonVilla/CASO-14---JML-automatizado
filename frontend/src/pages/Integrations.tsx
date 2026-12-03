import React, { useState, useEffect } from 'react';
import { CheckCircle2, Server, Zap, ExternalLink } from 'lucide-react';
import { ApiService } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const Integrations: React.FC = () => {
  const { hasAnyRole } = useAuth();
  const { language } = useLanguage();
  const isEn = language === 'en';
  const canManageIntegrations = hasAnyRole(['Superadministrador', 'Administrador IAM']);
  const [integrations, setIntegrations] = useState<any[]>([]);
  const [testingId, setTestingId] = useState<string | null>(null);
  const [testResult, setTestResult] = useState<any | null>(null);

  const loadStatus = async () => {
    try {
      const res = await ApiService.getIntegrationsStatus();
      setIntegrations(res);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadStatus();
  }, []);

  const handleTestConnection = async (id: string) => {
    try {
      setTestingId(id);
      setTestResult(null);
      const res = await ApiService.testIntegrationConnection(id);
      setTestResult(res);
    } catch (err: any) {
      setTestResult({ status: 'ERROR', message: err.message });
    } finally {
      setTestingId(null);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">
          {isEn ? 'Identity Integrations & Connectors' : 'Integraciones y Conectores de Identidad'}
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          {isEn
            ? 'Decoupled adapters for Microsoft Entra ID, Active Directory, Google Workspace, and n8n orchestration engine'
            : 'Adaptadores desacoplados para Microsoft Entra ID, Active Directory, Google Workspace y motor n8n'}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {integrations.map((item) => (
          <div key={item.id} className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl relative overflow-hidden">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-slate-800 border border-slate-700 flex items-center justify-center text-cyan-400">
                  <Server className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-base font-semibold text-slate-100">{item.name}</h3>
                  <span className="text-[11px] font-mono text-cyan-400">{item.system_type}</span>
                </div>
              </div>
              <span className="px-2.5 py-1 text-[10px] font-bold rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                <span>{item.health}</span>
              </span>
            </div>

            <div className="mt-5 space-y-2 text-xs border-t border-slate-800/80 pt-4">
              <div className="flex justify-between text-slate-400">
                <span>{isEn ? 'Operating Mode:' : 'Modo de Operación:'}</span>
                <span className="font-semibold text-slate-200">{item.mode}</span>
              </div>
              {item.webhook_url && (
                <div className="flex justify-between text-slate-400">
                  <span>{isEn ? 'n8n Webhook URL:' : 'URL Webhook n8n:'}</span>
                  <span className="font-mono text-[11px] text-cyan-300">{item.webhook_url}</span>
                </div>
              )}
            </div>

            <div className="mt-6 pt-4 border-t border-slate-800 flex items-center justify-between gap-2">
              <span className="text-[11px] text-slate-500">
                {isEn ? 'TLS v1.3 Encryption • Zero Trust' : 'Cifrado TLS v1.3 • Zero Trust'}
              </span>
              {canManageIntegrations ? (
                <div className="flex items-center gap-2">
                  {item.id === 'n8n-engine' && (
                    <a
                      href="http://localhost:5678"
                      target="_blank"
                      rel="noreferrer"
                      className="px-3 py-1.5 bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-400 border border-cyan-500/30 rounded-lg text-xs font-medium transition flex items-center gap-1.5"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                      <span>{isEn ? 'Open Console' : 'Abrir Consola'}</span>
                    </a>
                  )}
                  <button
                    onClick={() => handleTestConnection(item.id)}
                    disabled={testingId === item.id}
                    className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-medium transition flex items-center gap-2"
                  >
                    <Zap className={`w-3.5 h-3.5 ${testingId === item.id ? 'animate-bounce text-cyan-400' : 'text-amber-400'}`} />
                    <span>{isEn ? 'Test Connectivity' : 'Probar Conectividad'}</span>
                  </button>
                </div>
              ) : (
                <span className="text-[11px] text-slate-400 font-mono">
                  {isEn ? 'Connector Active' : 'Conector en Servicio'}
                </span>
              )}
            </div>
          </div>
        ))}
      </div>

      {testResult && (
        <div className="p-4 rounded-xl bg-slate-900 border border-cyan-500/30 text-xs">
          <div className="flex items-center gap-2 text-cyan-400 font-semibold mb-1">
            <CheckCircle2 className="w-4 h-4" />
            <span>
              {isEn
                ? 'Network & Credentials Diagnostic Result'
                : 'Resultado de Diagnóstico de Red y Credenciales'}
            </span>
          </div>
          <p className="text-slate-300">{testResult.message}</p>
          {testResult.latency_ms && (
            <p className="text-[11px] font-mono text-slate-400 mt-1">
              {isEn ? 'Verification latency:' : 'Latencia de verificación:'} {testResult.latency_ms} ms
            </p>
          )}
        </div>
      )}
    </div>
  );
};

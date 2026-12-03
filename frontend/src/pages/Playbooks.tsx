import React, { useState, useEffect } from 'react';
import { GitCommit, ArrowRight } from 'lucide-react';
import { ApiService } from '../services/api';
import { useLanguage } from '../contexts/LanguageContext';

export const Playbooks: React.FC = () => {
  const { language } = useLanguage();
  const isEn = language === 'en';
  const [playbooks, setPlaybooks] = useState<any[]>([]);
  const [, setLoading] = useState(true);

  useEffect(() => {
    const loadPlaybooks = async () => {
      try {
        setLoading(true);
        const res = await ApiService.request<any[]>('/playbooks/');
        setPlaybooks(res);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    loadPlaybooks();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">
          {isEn ? 'JML Automation Playbooks' : 'Playbooks de Automatización JML'}
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          {isEn
            ? 'Preconfigured versioned rules orchestrating provisioning actions across n8n and IAM connectors'
            : 'Reglas preconfiguradas y versionadas que orquestan las acciones de aprovisionamiento en n8n y conectores IAM'}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {playbooks.map((pb) => (
          <div key={pb.id} className="bg-slate-900 border border-slate-800 rounded-xl p-6 flex flex-col justify-between shadow-xl">
            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="font-mono text-[11px] font-bold text-cyan-400 bg-cyan-500/10 px-2.5 py-0.5 rounded border border-cyan-500/20">
                  {pb.code}
                </span>
                <span className="text-[10px] text-slate-400 font-mono flex items-center gap-1">
                  <GitCommit className="w-3 h-3 text-slate-500" />
                  v{pb.version}
                </span>
              </div>

              <h3 className="text-base font-semibold text-slate-100">{pb.name}</h3>
              <p className="text-xs text-slate-400 mt-2 leading-relaxed">{pb.description}</p>

              <div className="mt-4 pt-4 border-t border-slate-800/80 space-y-2 text-xs">
                <div className="flex items-center justify-between text-slate-400">
                  <span>{isEn ? 'Trigger:' : 'Disparador:'}</span>
                  <span className="font-semibold text-slate-200">{pb.event_type}</span>
                </div>
                <div className="flex items-center justify-between text-slate-400">
                  <span>{isEn ? 'Requires Approval:' : 'Requiere Aprobación:'}</span>
                  <span className={`font-semibold ${pb.requires_approval ? 'text-amber-400' : 'text-emerald-400'}`}>
                    {pb.requires_approval
                      ? isEn ? 'Yes (SoD)' : 'Sí (SoD)'
                      : isEn ? 'No (Automated)' : 'No (Automático)'}
                  </span>
                </div>
              </div>

              {pb.workflow_definition?.steps && (
                <div className="mt-4 pt-3 border-t border-slate-800/80">
                  <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                    {isEn ? 'Step Sequence:' : 'Secuencia de Pasos:'}
                  </span>
                  <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-mono">
                    {pb.workflow_definition.steps.map((st: string, idx: number) => (
                      <span key={idx} className="flex items-center gap-1 text-slate-300 bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
                        <span>{st}</span>
                        {idx < pb.workflow_definition.steps.length - 1 && <ArrowRight className="w-2.5 h-2.5 text-slate-500" />}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="mt-6 pt-3 border-t border-slate-800 flex items-center justify-between text-[11px]">
              <span className="text-emerald-400 flex items-center gap-1 font-medium">
                <span className="w-2 h-2 rounded-full bg-emerald-400" />
                {isEn ? 'Active Playbook' : 'Playbook Activo'}
              </span>
              <span className="text-slate-500">ISO 27001 A.5.16</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

import React, { useState, useEffect } from 'react';
import { X } from 'lucide-react';
import { ApiService } from '../services/api';
import { SecurityIncident } from '../types';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const Incidents: React.FC = () => {
  const { hasPermission } = useAuth();
  const { language } = useLanguage();
  const isEn = language === 'en';
  const canManageIncidents = hasPermission('incidents:write');
  const [incidents, setIncidents] = useState<SecurityIncident[]>([]);
  const [selectedInc, setSelectedInc] = useState<SecurityIncident | null>(null);
  const [resolutionNotes, setResolutionNotes] = useState('');
  const [, setLoading] = useState(true);

  const loadIncidents = async () => {
    try {
      setLoading(true);
      const res = await ApiService.getIncidents();
      setIncidents(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadIncidents();
  }, []);

  const handleResolve = async (id: string, status: string) => {
    try {
      await ApiService.updateIncident(id, {
        status,
        resolution_notes:
          resolutionNotes ||
          (isEn
            ? 'Incident mitigated and closed by security operator.'
            : 'Incidente mitigado y cerrado por operador de seguridad.')
      });
      setSelectedInc(null);
      setResolutionNotes('');
      loadIncidents();
    } catch (err: any) {
      alert(isEn ? `Error updating status: ${err.message}` : `Error al actualizar estado: ${err.message}`);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">
          {isEn ? 'Cybersecurity Incident Management' : 'Gestión de Incidencias de Ciberseguridad'}
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          {isEn
            ? 'Automated detection of provisioning anomalies, zombie accounts, and access disruptions'
            : 'Detección automática de anomalías en aprovisionamiento, cuentas zombi y disrupciones de acceso'}
        </p>
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Code' : 'Código'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Incident Title' : 'Título del Incidente'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Affected System' : 'Sistema Afectado'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Severity' : 'Severidad'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Status' : 'Estado'}</th>
                <th className="px-5 py-3.5 font-semibold text-right">{isEn ? 'Action' : 'Acción'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {incidents.map((inc) => (
                <tr key={inc.id} className="hover:bg-slate-800/40 transition">
                  <td className="px-5 py-3.5 font-mono text-cyan-400 font-bold">
                    {inc.incident_number}
                  </td>
                  <td className="px-5 py-3.5">
                    <span className="font-semibold text-slate-100 block">{inc.title}</span>
                    <span className="text-[11px] text-slate-400">{inc.description}</span>
                  </td>
                  <td className="px-5 py-3.5 font-mono text-[11px] text-slate-300">
                    {inc.affected_system || 'General / JML Engine'}
                  </td>
                  <td className="px-5 py-3.5">
                    <span
                      className={`px-2.5 py-1 text-[10px] font-bold rounded-full inline-block border ${
                        inc.severity === 'CRITICAL'
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                          : inc.severity === 'HIGH'
                          ? 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                          : 'bg-blue-500/10 text-blue-400 border-blue-500/30'
                      }`}
                    >
                      {inc.severity}
                    </span>
                  </td>
                  <td className="px-5 py-3.5">
                    <span
                      className={`px-2 py-0.5 text-[10px] font-semibold rounded-full inline-block ${
                        inc.status === 'RESOLVED' || inc.status === 'CLOSED'
                          ? 'text-emerald-400 bg-emerald-500/10 border border-emerald-500/20'
                          : 'text-amber-400 bg-amber-500/10 border border-amber-500/20'
                      }`}
                    >
                      {inc.status}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    {canManageIncidents ? (
                      <button
                        onClick={() => setSelectedInc(inc)}
                        className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-cyan-400 border border-slate-700 rounded-lg text-xs font-semibold ml-auto"
                      >
                        {isEn ? 'Manage' : 'Gestionar'}
                      </button>
                    ) : (
                      <span className="text-[11px] text-slate-500 font-medium">
                        {isEn ? 'Monitoring' : 'Monitoreo'}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Incident Details & Resolution Modal */}
      {selectedInc && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-base font-semibold text-white">
                {isEn ? `Manage Incident ${selectedInc.incident_number}` : `Gestión de Incidencia ${selectedInc.incident_number}`}
              </h3>
              <button onClick={() => setSelectedInc(null)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="mt-4 space-y-3 text-xs">
              <div>
                <span className="text-slate-400">{isEn ? 'Title:' : 'Título:'}</span>
                <p className="font-semibold text-slate-200 mt-0.5">{selectedInc.title}</p>
              </div>

              <div>
                <span className="text-slate-400">{isEn ? 'Technical Description:' : 'Descripción Técnica:'}</span>
                <p className="p-2.5 bg-slate-950 rounded-lg text-slate-300 mt-1 border border-slate-800 leading-relaxed">
                  {selectedInc.description}
                </p>
              </div>

              <div>
                <label className="block text-slate-400 mb-1">
                  {isEn ? 'Resolution / Closure Notes:' : 'Notas de Resolución / Cierre Documentado:'}
                </label>
                <textarea
                  rows={3}
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                  placeholder={
                    isEn
                      ? 'Detail remediation actions taken (e.g., tokens revoked, account forcefully disabled)...'
                      : 'Detalle las acciones de remediación ejecutadas (ej. tokens invalidados, cuenta deshabilitada forzosamente)...'
                  }
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-slate-200 focus:outline-none focus:border-cyan-500"
                />
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-slate-800 flex justify-end gap-3">
              <button
                onClick={() => handleResolve(selectedInc.id, 'IN_TRIAGE')}
                className="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold"
              >
                {isEn ? 'Move to Triage' : 'Pasar a Triaje'}
              </button>
              <button
                onClick={() => handleResolve(selectedInc.id, 'RESOLVED')}
                className="keep-white px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-emerald-600/20"
              >
                {isEn ? 'Resolve & Close' : 'Resolver y Cerrar'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

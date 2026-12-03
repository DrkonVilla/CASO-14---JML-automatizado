import React, { useState, useEffect } from 'react';
import { ShieldAlert, X, Send } from 'lucide-react';
import { ApiService } from '../services/api';
import { ApprovalRequest } from '../types';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const Approvals: React.FC = () => {
  const { hasPermission } = useAuth();
  const { language } = useLanguage();
  const isEn = language === 'en';
  const canApprove = hasPermission('approvals:approve');
  const [approvals, setApprovals] = useState<ApprovalRequest[]>([]);
  const [filter, setFilter] = useState<'ALL' | 'PENDING' | 'APPROVED' | 'REJECTED'>('PENDING');
  const [loading, setLoading] = useState(true);
  const [selectedReq, setSelectedReq] = useState<ApprovalRequest | null>(null);
  const [decisionReason, setDecisionReason] = useState('');
  const [showCreateModal, setShowCreateModal] = useState(false);

  const [newReq, setNewReq] = useState({
    title: '',
    justification: '',
    request_type: 'PRIVILEGED_ACCESS'
  });

  const loadApprovals = async () => {
    try {
      setLoading(true);
      const res = await ApiService.getApprovals(filter === 'ALL' ? undefined : filter);
      setApprovals(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadApprovals();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filter]);

  const handleDecision = async (decision: 'APPROVED' | 'REJECTED') => {
    if (!selectedReq) return;
    if (!decisionReason) {
      alert(
        isEn
          ? 'You must enter a formal justification or reason for the decision.'
          : 'Debe ingresar una justificación o motivo formal para la decisión.'
      );
      return;
    }

    try {
      await ApiService.decideApproval(selectedReq.id, decision, decisionReason);
      setSelectedReq(null);
      setDecisionReason('');
      loadApprovals();
    } catch (err: any) {
      alert(isEn ? `Error processing decision: ${err.message}` : `Error al procesar decisión: ${err.message}`);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await ApiService.request('/approvals/', {
        method: 'POST',
        body: JSON.stringify(newReq)
      });
      setShowCreateModal(false);
      setNewReq({ title: '', justification: '', request_type: 'PRIVILEGED_ACCESS' });
      loadApprovals();
    } catch (err: any) {
      alert(err.message || (isEn ? 'Error creating request' : 'Error al crear solicitud'));
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            {isEn ? 'Formal Access Approvals' : 'Gestión Formal de Aprobaciones'}
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            {isEn
              ? 'Authorization workflow for elevated privileges and Segregation of Duties (SoD) enforcement'
              : 'Flujo de autorización para privilegios elevados y control de Segregación de Funciones (SoD)'}
          </p>
        </div>

        <button
          onClick={() => setShowCreateModal(true)}
          className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow-lg shadow-cyan-600/20 transition flex items-center gap-2"
        >
          <Send className="w-3.5 h-3.5" />
          <span>{isEn ? 'New Access Request' : 'Nueva Solicitud de Acceso'}</span>
        </button>
      </div>

      {/* Segregation of Duties Notice */}
      <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 flex items-start gap-3">
        <ShieldAlert className="w-5 h-5 text-cyan-400 flex-shrink-0 mt-0.5" />
        <div className="text-xs">
          <h3 className="font-semibold text-slate-200">
            {isEn ? 'ISO/IEC 27001:2022 A.5.15 & A.5.18 Control' : 'Control ISO/IEC 27001:2022 A.5.15 y A.5.18'}
          </h3>
          <p className="text-slate-400 mt-0.5">
            {isEn
              ? 'System policies prevent the requester of privileged access from approving their own request (Self-Approval Prevention). Every ruling is recorded in the immutable audit trail.'
              : 'Las políticas del sistema impiden que el solicitante de un acceso privilegiado pueda aprobar su propia solicitud (Prevención de Autoaprobación). Todo dictamen queda registrado en la bitácora criptográfica e inalterable de auditoría.'}
          </p>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2 border-b border-slate-800 pb-2">
        {(['PENDING', 'APPROVED', 'REJECTED', 'ALL'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setFilter(tab)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
              filter === tab
                ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab === 'PENDING' && (isEn ? 'Pending' : 'Pendientes')}
            {tab === 'APPROVED' && (isEn ? 'Approved' : 'Aprobadas')}
            {tab === 'REJECTED' && (isEn ? 'Rejected' : 'Rechazadas')}
            {tab === 'ALL' && (isEn ? 'All Requests' : 'Todas las Solicitudes')}
          </button>
        ))}
      </div>

      {/* Approvals Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Request Title' : 'Título de la Solicitud'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Type' : 'Tipo'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Justification' : 'Justificación'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Requested Date' : 'Fecha Solicitud'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Status' : 'Estado'}</th>
                <th className="px-5 py-3.5 font-semibold text-right">{isEn ? 'Action' : 'Acción'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {approvals.map((req) => (
                <tr key={req.id} className="hover:bg-slate-800/40 transition">
                  <td className="px-5 py-3.5">
                    <span className="font-semibold text-slate-100 block">{req.title}</span>
                  </td>
                  <td className="px-5 py-3.5">
                    <span className="font-mono text-[11px] text-cyan-300 bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
                      {req.request_type}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-slate-400 max-w-xs truncate">{req.justification}</td>
                  <td className="px-5 py-3.5 text-slate-400 font-mono">
                    {new Date(req.requested_at).toLocaleDateString()}
                  </td>
                  <td className="px-5 py-3.5">
                    <span
                      className={`px-2.5 py-1 text-[10px] font-bold rounded-full inline-block border ${
                        req.status === 'APPROVED'
                          ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                          : req.status === 'REJECTED'
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                          : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                      }`}
                    >
                      {req.status}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    {req.status === 'PENDING' ? (
                      canApprove ? (
                        <button
                          onClick={() => setSelectedReq(req)}
                          className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-cyan-400 border border-slate-700 rounded-lg text-xs font-semibold transition ml-auto"
                        >
                          {isEn ? 'Review Request' : 'Evaluar Solicitud'}
                        </button>
                      ) : (
                        <span className="px-2.5 py-1 text-[10px] font-medium bg-amber-500/10 text-amber-400 border border-amber-500/20 rounded-full inline-block">
                          {isEn ? 'Awaiting Approver' : 'Pendiente Aprobador'}
                        </span>
                      )
                    ) : (
                      <span className="text-[11px] text-slate-500 font-medium">
                        {req.decision_reason || (isEn ? 'Closed ruling' : 'Dictamen cerrado')}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
              {approvals.length === 0 && !loading && (
                <tr>
                  <td colSpan={6} className="px-5 py-8 text-center text-slate-500">
                    {isEn ? 'No approval requests in this status.' : 'No hay solicitudes de aprobación en este estado.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Decision Modal */}
      {selectedReq && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-base font-semibold text-white">
                {isEn ? 'Approval Decision' : 'Dictamen de Aprobación'}
              </h3>
              <button onClick={() => setSelectedReq(null)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="mt-4 space-y-3 text-xs">
              <div>
                <span className="text-slate-400">{isEn ? 'Request:' : 'Solicitud:'}</span>
                <p className="font-semibold text-slate-200 mt-0.5">{selectedReq.title}</p>
              </div>

              <div>
                <span className="text-slate-400">
                  {isEn ? 'Requester Justification:' : 'Justificación del Solicitante:'}
                </span>
                <p className="p-2.5 bg-slate-950 rounded-lg text-slate-300 mt-1 border border-slate-800">
                  {selectedReq.justification}
                </p>
              </div>

              <div>
                <label className="block text-slate-400 mb-1">
                  {isEn ? 'Decision Reason / Evidence:' : 'Motivo / Evidencia de la Decisión:'}
                </label>
                <textarea
                  rows={3}
                  value={decisionReason}
                  onChange={(e) => setDecisionReason(e.target.value)}
                  placeholder={
                    isEn
                      ? 'e.g. Approved per ITSM-5891 ticket after manager verification...'
                      : 'Ej. Aprobado según ticket ITSM-5891 tras validación con gerencia...'
                  }
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-slate-200 focus:outline-none focus:border-cyan-500"
                />
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-slate-800 flex justify-end gap-3">
              <button
                onClick={() => handleDecision('REJECTED')}
                className="px-4 py-2 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 rounded-lg text-xs font-semibold transition"
              >
                {isEn ? 'Reject' : 'Rechazar'}
              </button>
              <button
                onClick={() => handleDecision('APPROVED')}
                className="keep-white px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-emerald-600/20 transition"
              >
                {isEn ? 'Approve & Grant' : 'Aprobar y Conceder'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Create Request Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-base font-semibold text-white">
                {isEn ? 'New Access Request' : 'Nueva Solicitud de Acceso'}
              </h3>
              <button onClick={() => setShowCreateModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreate} className="space-y-4 mt-4 text-xs">
              <div>
                <label className="block text-slate-400 mb-1">
                  {isEn ? 'Request Title' : 'Título de la Solicitud'}
                </label>
                <input
                  type="text"
                  required
                  value={newReq.title}
                  onChange={(e) => setNewReq({ ...newReq, title: e.target.value })}
                  placeholder={
                    isEn
                      ? 'e.g. Temporary Access to Domain Administrators Group'
                      : 'Ej. Acceso Temporal a Grupo de Administradores de Dominio'
                  }
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                />
              </div>

              <div>
                <label className="block text-slate-400 mb-1">
                  {isEn ? 'Request Type' : 'Tipo de Solicitud'}
                </label>
                <select
                  value={newReq.request_type}
                  onChange={(e) => setNewReq({ ...newReq, request_type: e.target.value })}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                >
                  <option value="PRIVILEGED_ACCESS">
                    {isEn ? 'Privileged Access / Critical Role' : 'Acceso Privilegiado / Rol Crítico'}
                  </option>
                  <option value="MOVER_EXCEPTION">
                    {isEn ? 'Role Transition Exception (Mover)' : 'Excepción en Cambio de Puesto'}
                  </option>
                  <option value="SPECIAL_LICENSE">
                    {isEn ? 'Special License Assignment' : 'Asignación de Licencia Especial'}
                  </option>
                </select>
              </div>

              <div>
                <label className="block text-slate-400 mb-1">
                  {isEn ? 'Business Justification' : 'Justificación del Negocio'}
                </label>
                <textarea
                  rows={3}
                  required
                  value={newReq.justification}
                  onChange={(e) => setNewReq({ ...newReq, justification: e.target.value })}
                  placeholder={
                    isEn
                      ? 'Specify operational need and required validity period...'
                      : 'Detalle el requerimiento operativo y el tiempo de vigencia necesario...'
                  }
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-slate-200"
                />
              </div>

              <div className="pt-4 flex justify-end gap-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg text-slate-300 font-medium"
                >
                  {isEn ? 'Cancel' : 'Cancelar'}
                </button>
                <button
                  type="submit"
                  className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 rounded-lg text-white font-medium"
                >
                  {isEn ? 'Submit to Workflow' : 'Enviar a Flujo'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

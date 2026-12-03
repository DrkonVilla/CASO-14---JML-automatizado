import React, { useState, useEffect } from 'react';
import {
  UserCheck,
  Play,
  CheckCircle2,
  UserPlus,
  ArrowRightLeft,
  UserX,
  X
} from 'lucide-react';
import { ApiService } from '../services/api';
import { HREvent, Employee, WorkflowExecution } from '../types';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const HREvents: React.FC = () => {
  const { hasPermission } = useAuth();
  const { language } = useLanguage();
  const isEn = language === 'en';
  const canWriteEvent = hasPermission('hr_events:write');
  const canExecute = hasPermission('provisioning:execute');
  const [events, setEvents] = useState<HREvent[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [departments, setDepartments] = useState<any[]>([]);
  const [positions, setPositions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedExecution, setSelectedExecution] = useState<WorkflowExecution | null>(null);
  const [executingId, setExecutingId] = useState<string | null>(null);
  const [showNewEventModal, setShowNewEventModal] = useState(false);

  const [eventForm, setEventForm] = useState({
    event_type: 'JOINER',
    employee_id: '',
    effective_date: new Date().toISOString().split('T')[0]
  });
  const [targetDeptId, setTargetDeptId] = useState('');
  const [targetPosId, setTargetPosId] = useState('');

  const loadData = async () => {
    try {
      setLoading(true);
      const [evs, emps, depts, poss] = await Promise.all([
        ApiService.getHREvents(),
        ApiService.getEmployees(),
        ApiService.getDepartments(),
        ApiService.getPositions()
      ]);
      setEvents(evs);
      setEmployees(emps);
      setDepartments(depts);
      setPositions(poss);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreateEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payloadToSend: any = { ...eventForm };
      if (eventForm.event_type === 'MOVER') {
        payloadToSend.payload = {
          target_department_id: targetDeptId || undefined,
          target_position_id: targetPosId || undefined
        };
      }
      await ApiService.createHREvent(payloadToSend);
      setShowNewEventModal(false);
      setTargetDeptId('');
      setTargetPosId('');
      loadData();
    } catch (err: any) {
      alert(err.message || (isEn ? 'Error registering JML event' : 'Error al registrar evento JML'));
    }
  };

  const handleExecute = async (eventId: string) => {
    try {
      setExecutingId(eventId);
      const execution = await ApiService.executeHREvent(eventId);
      setSelectedExecution(execution);
      loadData();
    } catch (err: any) {
      alert(isEn ? `Orchestration failure: ${err.message}` : `Fallo en orquestación: ${err.message}`);
    } finally {
      setExecutingId(null);
    }
  };

  const getEventBadge = (type: string) => {
    switch (type) {
      case 'JOINER':
        return (
          <span className="px-2.5 py-1 text-[11px] font-bold rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5 w-fit">
            <UserPlus className="w-3 h-3" />
            <span>{isEn ? 'ONBOARD (JOINER)' : 'ALTA (JOINER)'}</span>
          </span>
        );
      case 'MOVER':
        return (
          <span className="px-2.5 py-1 text-[11px] font-bold rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 flex items-center gap-1.5 w-fit">
            <ArrowRightLeft className="w-3 h-3" />
            <span>{isEn ? 'ROLE CHANGE (MOVER)' : 'CAMBIO (MOVER)'}</span>
          </span>
        );
      case 'LEAVER':
        return (
          <span className="px-2.5 py-1 text-[11px] font-bold rounded-full bg-rose-500/10 text-rose-400 border border-rose-500/30 flex items-center gap-1.5 w-fit">
            <UserX className="w-3 h-3" />
            <span>{isEn ? 'OFFBOARD (LEAVER)' : 'BAJA (LEAVER)'}</span>
          </span>
        );
      default:
        return null;
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            {isEn ? 'JML Lifecycle Orchestration' : 'Orquestación del Ciclo JML'}
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            {isEn
              ? 'Auditable execution of joiners, differential role transitions, and offboarding with token revocation'
              : 'Ejecución auditable de altas, cambios diferenciales de rol y bajas con revocación de tokens'}
          </p>
        </div>

        {canWriteEvent && (
          <button
            onClick={() => setShowNewEventModal(true)}
            className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow-lg shadow-cyan-600/20 transition flex items-center gap-2"
          >
            <UserCheck className="w-3.5 h-3.5" />
            <span>{isEn ? 'Register HR Event' : 'Registrar Evento de RR. HH.'}</span>
          </button>
        )}
      </div>

      {/* Events Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Event Type' : 'Tipo de Evento'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Affected Employee' : 'Colaborador Afectado'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Effective Date' : 'Fecha Efectiva'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Audit Correlation ID' : 'Correlativo Auditable'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Status' : 'Estado'}</th>
                <th className="px-5 py-3.5 font-semibold text-right">{isEn ? 'Action' : 'Acción'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {events.map((ev) => {
                const emp = employees.find((e) => e.id === ev.employee_id) || ev.employee;
                const isExecuting = executingId === ev.id;
                return (
                  <tr key={ev.id} className="hover:bg-slate-800/40 transition">
                    <td className="px-5 py-3.5">{getEventBadge(ev.event_type)}</td>
                    <td className="px-5 py-3.5">
                      <div>
                        <span className="font-semibold text-slate-100 block">
                          {emp ? `${emp.first_name} ${emp.last_name}` : isEn ? 'Identity not found' : 'Identidad no encontrada'}
                        </span>
                        <span className="text-[11px] text-slate-400 font-mono">{emp?.email || ev.employee_id}</span>
                      </div>
                    </td>
                    <td className="px-5 py-3.5 text-slate-400 font-mono">{ev.effective_date}</td>
                    <td className="px-5 py-3.5">
                      <span className="font-mono text-[10px] bg-slate-950 px-2 py-0.5 rounded border border-slate-800 text-cyan-400">
                        {ev.correlation_id}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={`px-2.5 py-1 text-[10px] font-bold rounded-full inline-block border ${
                          ev.status === 'COMPLETED'
                            ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                            : ev.status === 'IN_PROGRESS'
                            ? 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30'
                            : ev.status === 'FAILED'
                            ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                            : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                        }`}
                      >
                        {ev.status}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      {ev.status === 'PENDING' ? (
                        canExecute ? (
                          <button
                            onClick={() => handleExecute(ev.id)}
                            disabled={isExecuting}
                            className="keep-white px-3 py-1.5 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-cyan-600/20 transition flex items-center gap-1.5 ml-auto disabled:opacity-50"
                          >
                            {isExecuting ? (
                              <>
                                <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                                <span>{isEn ? 'Running...' : 'Ejecutando...'}</span>
                              </>
                            ) : (
                              <>
                                <Play className="w-3 h-3" />
                                <span>{isEn ? 'Run Workflow' : 'Ejecutar Flujo'}</span>
                              </>
                            )}
                          </button>
                        ) : (
                          <span className="px-2.5 py-1 text-[10px] font-medium bg-amber-500/10 text-amber-400 border border-amber-500/20 rounded-full inline-block">
                            {isEn ? 'Pending IT' : 'Pendiente TI'}
                          </span>
                        )
                      ) : (
                        <span className="text-[11px] text-slate-500 font-medium italic">
                          {isEn ? 'Completed' : 'Completado'}
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
              {events.length === 0 && !loading && (
                <tr>
                  <td colSpan={6} className="px-5 py-8 text-center text-slate-500">
                    {isEn ? 'No HR lifecycle events recorded.' : 'No hay eventos de RR. HH. registrados.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Execution Results & Step Inspection Modal */}
      {selectedExecution && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-2xl w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
                  <CheckCircle2 className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-white">
                    {isEn ? 'JML Provisioning Trace' : 'Traza de Aprovisionamiento JML'}
                  </h3>
                  <span className="text-[11px] font-mono text-cyan-400">
                    {isEn ? 'Correlation ID:' : 'Correlativo:'} {selectedExecution.correlation_id}
                  </span>
                </div>
              </div>
              <button onClick={() => setSelectedExecution(null)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="mt-4 space-y-3 max-h-[60vh] overflow-y-auto pr-2">
              <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 flex items-center justify-between text-xs">
                <span className="text-slate-400">{isEn ? 'Execution Engine:' : 'Motor de Ejecución:'}</span>
                <div className="flex items-center gap-2">
                  <span
                    className={`px-2.5 py-1 rounded-full font-mono font-bold text-[11px] ${
                      selectedExecution.execution_engine === 'N8N_ENGINE'
                        ? 'bg-amber-500/10 text-amber-400 border border-amber-500/30 flex items-center gap-1.5'
                        : 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
                    }`}
                  >
                    {selectedExecution.execution_engine === 'N8N_ENGINE'
                      ? '⚡ n8n Workflow Engine'
                      : selectedExecution.execution_engine}
                  </span>
                  {selectedExecution.n8n_execution_id && (
                    <span className="text-[11px] font-mono text-slate-400 bg-slate-900 border border-slate-800 px-2 py-0.5 rounded">
                      n8n ID: {selectedExecution.n8n_execution_id}
                    </span>
                  )}
                </div>
              </div>

              {selectedExecution.error_message && (
                <div className="p-3 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-xs">
                  <p className="font-semibold">{isEn ? 'Execution Failure:' : 'Fallo en Ejecución:'}</p>
                  <p className="mt-1 font-mono text-[11px]">{selectedExecution.error_message}</p>
                </div>
              )}

              <div className="space-y-2 mt-4">
                <h4 className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
                  {isEn ? 'Executed IAM Connector Steps:' : 'Pasos Ejecutados en Conectores IAM:'}
                </h4>
                {selectedExecution.steps?.map((step) => (
                  <div key={step.id || step.step_number} className="p-3 bg-slate-950/80 rounded-lg border border-slate-800 flex items-start gap-3">
                    <div className="w-6 h-6 rounded-full bg-slate-800 text-cyan-400 font-mono text-xs flex items-center justify-center flex-shrink-0 mt-0.5">
                      {step.step_number}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-semibold text-slate-200">{step.step_name}</span>
                        <span className="text-[10px] font-bold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                          {step.status}
                        </span>
                      </div>
                      {step.target_system && (
                        <p className="text-[11px] text-cyan-400 mt-0.5 font-mono">
                          {isEn ? 'System:' : 'Sistema:'} {step.target_system}
                        </p>
                      )}
                      {step.output_payload && (
                        <pre className="mt-2 p-2 bg-slate-900 rounded text-[10px] font-mono text-slate-400 overflow-x-auto border border-slate-800/80">
                          {JSON.stringify(step.output_payload, null, 2)}
                        </pre>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="mt-5 pt-4 border-t border-slate-800 flex justify-end">
              <button
                onClick={() => setSelectedExecution(null)}
                className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold"
              >
                {isEn ? 'Close Details' : 'Cerrar Detalle'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* New Event Modal */}
      {showNewEventModal && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-base font-semibold text-white">
                {isEn ? 'Register JML Event' : 'Registrar Evento JML'}
              </h3>
              <button onClick={() => setShowNewEventModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateEvent} className="space-y-4 mt-4 text-xs">
              <div>
                <label className="block text-slate-400 mb-1">{isEn ? 'Event Type' : 'Tipo de Evento'}</label>
                <select
                  value={eventForm.event_type}
                  onChange={(e) => setEventForm({ ...eventForm, event_type: e.target.value })}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                >
                  <option value="JOINER">
                    {isEn ? 'JOINER - New Employee Onboarding' : 'ALTA (JOINER) - Nuevo Colaborador'}
                  </option>
                  <option value="MOVER">
                    {isEn ? 'MOVER - Role Transfer or Promotion' : 'CAMBIO (MOVER) - Traslado o Promoción'}
                  </option>
                  <option value="LEAVER">
                    {isEn ? 'LEAVER - Offboarding & Revocation' : 'BAJA (LEAVER) - Desvinculación y Revocación'}
                  </option>
                </select>
              </div>

              <div>
                <label className="block text-slate-400 mb-1">{isEn ? 'Employee' : 'Colaborador'}</label>
                <select
                  required
                  value={eventForm.employee_id}
                  onChange={(e) => setEventForm({ ...eventForm, employee_id: e.target.value })}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                >
                  <option value="">{isEn ? 'Select employee...' : 'Seleccione colaborador...'}</option>
                  {employees.map((emp) => (
                    <option key={emp.id} value={emp.id}>
                      {emp.first_name} {emp.last_name} ({emp.email}) - {emp.status}
                    </option>
                  ))}
                </select>
              </div>

              {eventForm.event_type === 'MOVER' && (
                <div className="p-3 bg-cyan-950/20 border border-cyan-800/40 rounded-lg space-y-3">
                  <div className="text-[11px] font-semibold text-cyan-400 flex items-center gap-1.5">
                    <ArrowRightLeft className="w-3.5 h-3.5" />
                    <span>{isEn ? 'Transfer / Promotion Parameters' : 'Parámetros de Reubicación / Promoción'}</span>
                  </div>
                  <div>
                    <label className="block text-slate-400 mb-1">
                      {isEn ? 'Target Department' : 'Nuevo Departamento Destino'}
                    </label>
                    <select
                      value={targetDeptId}
                      onChange={(e) => setTargetDeptId(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                    >
                      <option value="">{isEn ? 'Keep current department...' : 'Mantener departamento actual...'}</option>
                      {departments.map((d) => (
                        <option key={d.id} value={d.id}>
                          {d.name} ({d.code})
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-slate-400 mb-1">
                      {isEn ? 'Target Position / Role' : 'Nuevo Cargo / Puesto Destino'}
                    </label>
                    <select
                      value={targetPosId}
                      onChange={(e) => setTargetPosId(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                    >
                      <option value="">{isEn ? 'Keep current role...' : 'Mantener cargo actual...'}</option>
                      {positions.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.title} ({p.code})
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              )}

              <div>
                <label className="block text-slate-400 mb-1">{isEn ? 'Effective Date' : 'Fecha Efectiva'}</label>
                <input
                  type="date"
                  required
                  value={eventForm.effective_date}
                  onChange={(e) => setEventForm({ ...eventForm, effective_date: e.target.value })}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200"
                />
              </div>

              <div className="pt-4 flex justify-end gap-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowNewEventModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg text-slate-300 font-medium"
                >
                  {isEn ? 'Cancel' : 'Cancelar'}
                </button>
                <button
                  type="submit"
                  className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 rounded-lg text-white font-medium"
                >
                  {isEn ? 'Create Event' : 'Crear Evento'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Users,
  ShieldCheck,
  UserPlus,
  ArrowRightLeft,
  UserX,
  AlertTriangle,
  Clock,
  CheckCircle2,
  XCircle,
  FileCheck,
  TrendingUp,
  Cpu,
  Layers,
  Sparkles,
  ExternalLink
} from 'lucide-react';
import { ApiService } from '../services/api';
import { DashboardKPIs } from '../types';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [data, setData] = useState<{
    kpis: DashboardKPIs;
    department_distribution: { department: string; count: number }[];
    connected_systems: any[];
    recent_reconciliation: any;
  } | null>(null);
  const [loading, setLoading] = useState(true);

  const loadStats = async () => {
    try {
      setLoading(true);
      const res = await ApiService.getDashboardStats();
      setData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStats();
  }, []);

  if (loading || !data) {
    return (
      <div className="flex items-center justify-center h-96 text-slate-500">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-xs font-mono">CARGANDO MÉTRICAS JML Y CONCILIACIÓN...</p>
        </div>
      </div>
    );
  }

  const { kpis, department_distribution, connected_systems, recent_reconciliation } = data;
  const hasAnomalies = kpis.orphan_accounts > 0 || kpis.zombie_accounts > 0 || kpis.residual_access_detected > 0;

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Title & Quick Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">Centro de Control de Identidades y Accesos</h2>
          <p className="text-xs text-slate-400 mt-1">
            Monitoreo en tiempo real del ciclo Joiner – Mover – Leaver y cumplimiento ISO/IEC 27001:2022
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/hr-events')}
            className="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow-lg shadow-cyan-600/20 transition flex items-center gap-2"
          >
            <UserPlus className="w-3.5 h-3.5" />
            <span>Gestionar Evento JML</span>
          </button>
          <button
            onClick={() => navigate('/reports')}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-lg border border-slate-700 transition flex items-center gap-2"
          >
            <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
            <span>Descargar Reporte</span>
          </button>
        </div>
      </div>

      {/* Critical Security Reconciliation Banner */}
      {hasAnomalies && (
        <div className="p-4 rounded-xl bg-gradient-to-r from-amber-500/10 via-amber-500/5 to-transparent border border-amber-500/30 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center flex-shrink-0">
              <AlertTriangle className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-amber-300">
                Discrepancias de Identidad Detectadas en Conciliación Continua
              </h3>
              <p className="text-xs text-slate-300 mt-0.5">
                Se identificaron <span className="font-semibold text-amber-400">{kpis.orphan_accounts} cuentas huérfanas</span>,{' '}
                <span className="font-semibold text-rose-400">{kpis.zombie_accounts} cuentas zombi</span> y{' '}
                <span className="font-semibold text-amber-400">{kpis.residual_access_detected} accesos residuales</span>.
              </p>
            </div>
          </div>
          <button
            onClick={() => navigate('/audit')}
            className="px-3 py-1.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 rounded-lg text-xs font-medium transition flex items-center gap-1.5"
          >
            <span>Auditar Inconsistencias</span>
            <ExternalLink className="w-3 h-3" />
          </button>
        </div>
      )}

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Colaboradores */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Colaboradores</span>
            <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">{kpis.active_employees}</span>
            <span className="text-xs text-slate-400">activos de {kpis.total_employees}</span>
          </div>
          <div className="mt-3 flex items-center gap-3 text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span>+{kpis.pending_joiners} pendientes</span>
            <span>•</span>
            <span className="text-rose-400">{kpis.terminated_employees} bajas</span>
          </div>
        </div>

        {/* Cuentas Gestionadas */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Cuentas Cloud / AD</span>
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20">
              <Layers className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">{kpis.active_accounts}</span>
            <span className="text-xs text-slate-400">activas</span>
          </div>
          <div className="mt-3 flex items-center gap-3 text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span className="text-amber-400">{kpis.suspended_accounts} suspendidas</span>
            <span>•</span>
            <span className="text-rose-400">{kpis.orphan_accounts} huérfanas</span>
          </div>
        </div>

        {/* Automatizaciones JML */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Eventos JML Ejecutados</span>
            <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              <CheckCircle2 className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">
              {kpis.joiners_processed + kpis.movers_processed + kpis.leavers_processed}
            </span>
            <span className="text-xs text-emerald-400 font-semibold">{kpis.sla_compliance_rate}% SLA</span>
          </div>
          <div className="mt-3 flex items-center justify-between text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span>{kpis.joiners_processed} Altas</span>
            <span>{kpis.movers_processed} Cambios</span>
            <span>{kpis.leavers_processed} Bajas</span>
          </div>
        </div>

        {/* Eficiencia y Ahorro Operativo */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Tiempo Ahorrado (Hipótesis)</span>
            <div className="p-2 rounded-lg bg-purple-500/10 text-purple-400 border border-purple-500/20">
              <Clock className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">{kpis.hours_saved_hypothesis} hrs</span>
            <span className="text-xs text-slate-400">~{kpis.avg_provisioning_seconds}s por flujo</span>
          </div>
          <div className="mt-3 flex items-center gap-2 text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span className="text-cyan-400 font-mono">1h / evento</span>
            <span>hipótesis configurable</span>
          </div>
        </div>
      </div>

      {/* Second Row: Connected Systems Health & Department Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Connected Systems Status */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-6">
          <div className="flex items-center justify-between mb-5">
            <div>
              <h3 className="text-sm font-semibold text-white">Sistemas IAM Conectados</h3>
              <p className="text-xs text-slate-400">Estado de los conectores de identidad y aprovisionamiento</p>
            </div>
            <button
              onClick={() => navigate('/integrations')}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center gap-1"
            >
              <span>Ver Configuración</span>
              <ExternalLink className="w-3 h-3" />
            </button>
          </div>

          <div className="space-y-3">
            {connected_systems.map((sys: any) => (
              <div
                key={sys.name}
                className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800/80 flex items-center justify-between"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center text-cyan-400 border border-slate-700">
                    <Cpu className="w-4 h-4" />
                  </div>
                  <div>
                    <span className="text-xs font-semibold text-slate-200 block">{sys.name}</span>
                    <span className="text-[10px] text-slate-400">
                      {sys.type} • {sys.is_simulated ? 'Modo Simulado' : 'Conector en la Nube'}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-6">
                  <div className="text-right hidden sm:block">
                    <span className="text-xs font-semibold text-slate-200 block">{sys.accounts_managed}</span>
                    <span className="text-[10px] text-slate-500">cuentas</span>
                  </div>
                  <span className="px-2.5 py-1 text-[11px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded-full flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                    <span>{sys.status}</span>
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Department Activity Distribution */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
          <div className="mb-5">
            <h3 className="text-sm font-semibold text-white">Distribución por Área</h3>
            <p className="text-xs text-slate-400">Colaboradores por departamento</p>
          </div>

          <div className="space-y-4">
            {department_distribution.map((d) => {
              const total = kpis.total_employees || 1;
              const pct = Math.round((d.count / total) * 100);
              return (
                <div key={d.department}>
                  <div className="flex items-center justify-between text-xs mb-1.5">
                    <span className="text-slate-300 font-medium truncate max-w-[180px]">{d.department}</span>
                    <span className="text-slate-400 font-mono">{d.count} ({pct}%)</span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};


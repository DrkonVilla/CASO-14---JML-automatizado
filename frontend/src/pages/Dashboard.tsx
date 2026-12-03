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
  ExternalLink,
  RotateCcw,
  Search,
  BellRing,
  Zap
} from 'lucide-react';
import { ApiService } from '../services/api';
import { DashboardKPIs } from '../types';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { hasAnyRole } = useAuth();
  const { language, t } = useLanguage();
  const isEn = language === 'en';
  const canManageIAM = hasAnyRole(['Superadministrador', 'Administrador IAM']);
  const canViewPlaybooks = hasAnyRole(['Superadministrador', 'Administrador IAM', 'Operador TI', 'Auditor']);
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
          <p className="text-xs font-mono">{t('common.loading_metrics')}</p>
        </div>
      </div>
    );
  }

  const { kpis, department_distribution, connected_systems, recent_reconciliation } = data;
  const hasAnomalies = kpis.orphan_accounts > 0 || kpis.zombie_accounts > 0 || kpis.residual_access_detected > 0;

  const n8nWorkflows = [
    {
      id: '7yfVots9MKe7mR7l',
      file: '01_joiner_workflow.json',
      title: isEn ? 'JML-01 · Automated Onboarding (Joiner)' : 'JML-01 · Onboarding Automatizado (Joiner)',
      description: isEn
        ? 'Coordinated provisioning across Entra ID, Active Directory, and Google Workspace applying the RBAC matrix.'
        : 'Aprovisionamiento coordinado en Entra ID, Active Directory y Google Workspace aplicando matriz RBAC.',
      trigger: 'Webhook (/webhook/jml-joiner)',
      policy: 'ISO 27001 A.5.16',
      badgeColor: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
      icon: UserPlus
    },
    {
      id: 'cQqcQALQlUABioLu',
      file: '02_mover_workflow.json',
      title: isEn ? 'JML-02 · Differential Role Transition (Mover)' : 'JML-02 · Cambio de Puesto Diferencial (Mover)',
      description: isEn
        ? 'Delta privilege computation (Current \\ Target) to revoke obsolete access and prevent privilege creep.'
        : 'Cálculo delta de privilegios (Current \\ Target) para revocar accesos obsoletos y evitar acumulación de permisos.',
      trigger: 'Webhook (/webhook/jml-mover)',
      policy: 'ISO 27001 A.5.18',
      badgeColor: 'text-blue-400 bg-blue-500/10 border-blue-500/20',
      icon: ArrowRightLeft
    },
    {
      id: 'HQbTkqSFAZrJT0vk',
      file: '03_leaver_workflow.json',
      title: isEn ? 'JML-03 · Secure Offboarding & Full Revocation (Leaver)' : 'JML-03 · Baja Segura y Revocación Total (Leaver)',
      description: isEn
        ? 'Non-destructive suspension, immediate session token revocation, and legal hold preservation.'
        : 'Suspensión no destructiva, revocación inmediata de tokens de sesión y retención legal de buzones.',
      trigger: 'Webhook (/webhook/jml-leaver)',
      policy: 'ISO 27001 A.5.18 & A.8.15',
      badgeColor: 'text-rose-400 bg-rose-500/10 border-rose-500/20',
      icon: UserX
    },
    {
      id: 'k9fVots9MKe7mR74',
      file: '04_error_retry_workflow.json',
      title: isEn ? 'JML-04 · Retries & Resilience (Exponential Backoff)' : 'JML-04 · Reintentos y Resiliencia (Backoff Exponencial)',
      description: isEn
        ? 'Automated retry policies with exponential backoff (30s, 60s, 120s) for transient IAM API failures.'
        : 'Políticas de reintento automático con retroceso exponencial (30s, 60s, 120s) ante fallos transitorios en APIs IAM.',
      trigger: 'Webhook (/webhook/jml-retry-handler)',
      policy: isEn ? 'IAM High Availability' : 'Alta Disponibilidad IAM',
      badgeColor: 'text-amber-400 bg-amber-500/10 border-amber-500/20',
      icon: RotateCcw
    },
    {
      id: 'p8qBQALQlUABioL5',
      file: '05_reconciliation_workflow.json',
      title: isEn ? 'JML-05 · Periodic Reconciliation & Orphan Accounts' : 'JML-05 · Conciliación Periódica y Cuentas Huérfanas',
      description: isEn
        ? 'Scheduled audits (cron) cross-checking active directory identities against the authoritative HR source.'
        : 'Auditorías programadas (cron) para cotejar identidades activas en sistemas vs. directorio autoritativo.',
      trigger: isEn ? 'Weekly Cron & Webhook (/webhook/jml-reconciliation)' : 'Cron Semanal & Webhook (/webhook/jml-reconciliation)',
      policy: 'ISO 27001 A.5.16 (Zero Drift)',
      badgeColor: 'text-purple-400 bg-purple-500/10 border-purple-500/20',
      icon: Search
    },
    {
      id: 'w7bTkqSFAZrJT0v6',
      file: '06_alerts_notification_workflow.json',
      title: isEn ? 'JML-06 · Incident Alerts & Notifications' : 'JML-06 · Alertas de Incidentes y Notificaciones',
      description: isEn
        ? 'Severity-based anomaly classification (Critical, High, Medium, Low) and multi-channel routing to SOC/CISO.'
        : 'Clasificación de anomalías por severidad (Crítica, Alta, Media, Baja) y enrutamiento multicanal a SOC/CISO.',
      trigger: 'Webhook (/webhook/jml-alerts)',
      policy: 'ISO 27001 A.8.15 & A.8.16',
      badgeColor: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
      icon: BellRing
    }
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Title & Quick Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            {isEn ? 'Identity & Access Operations Center' : 'Centro de Control de Identidades y Accesos'}
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            {isEn
              ? 'Real-time monitoring of Joiner – Mover – Leaver lifecycle and ISO/IEC 27001:2022 compliance'
              : 'Monitoreo en tiempo real del ciclo Joiner – Mover – Leaver y cumplimiento ISO/IEC 27001:2022'}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/hr-events')}
            className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow-lg shadow-cyan-600/20 transition flex items-center gap-2"
          >
            <UserPlus className="w-3.5 h-3.5" />
            <span>{isEn ? 'Manage JML Event' : 'Gestionar Evento JML'}</span>
          </button>
          <button
            onClick={() => navigate('/reports')}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-lg border border-slate-700 transition flex items-center gap-2"
          >
            <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
            <span>{isEn ? 'Download Report' : 'Descargar Reporte'}</span>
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
                {isEn
                  ? 'Identity Discrepancies Detected in Continuous Reconciliation'
                  : 'Discrepancias de Identidad Detectadas en Conciliación Continua'}
              </h3>
              <p className="text-xs text-slate-300 mt-0.5">
                {isEn ? 'Identified ' : 'Se identificaron '}
                <span className="font-semibold text-amber-400">
                  {kpis.orphan_accounts} {isEn ? 'orphan accounts' : 'cuentas huérfanas'}
                </span>,{' '}
                <span className="font-semibold text-rose-400">
                  {kpis.zombie_accounts} {isEn ? 'zombie accounts' : 'cuentas zombi'}
                </span>{' '}
                {isEn ? 'and ' : 'y '}
                <span className="font-semibold text-amber-400">
                  {kpis.residual_access_detected} {isEn ? 'residual accesses' : 'accesos residuales'}
                </span>.
              </p>
            </div>
          </div>
          <button
            onClick={() => navigate('/audit')}
            className="px-3 py-1.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 rounded-lg text-xs font-medium transition flex items-center gap-1.5"
          >
            <span>{isEn ? 'Audit Inconsistencies' : 'Auditar Inconsistencias'}</span>
            <ExternalLink className="w-3 h-3" />
          </button>
        </div>
      )}

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Colaboradores */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
              {isEn ? 'Employees' : 'Colaboradores'}
            </span>
            <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">{kpis.active_employees}</span>
            <span className="text-xs text-slate-400">
              {isEn ? `active of ${kpis.total_employees}` : `activos de ${kpis.total_employees}`}
            </span>
          </div>
          <div className="mt-3 flex items-center gap-3 text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span>+{kpis.pending_joiners} {isEn ? 'pending' : 'pendientes'}</span>
            <span>•</span>
            <span className="text-rose-400">{kpis.terminated_employees} {isEn ? 'leavers' : 'bajas'}</span>
          </div>
        </div>

        {/* Cuentas Gestionadas */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
              {isEn ? 'Cloud / AD Accounts' : 'Cuentas Cloud / AD'}
            </span>
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20">
              <Layers className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">{kpis.active_accounts}</span>
            <span className="text-xs text-slate-400">{isEn ? 'active' : 'activas'}</span>
          </div>
          <div className="mt-3 flex items-center gap-3 text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span className="text-amber-400">{kpis.suspended_accounts} {isEn ? 'suspended' : 'suspendidas'}</span>
            <span>•</span>
            <span className="text-rose-400">{kpis.orphan_accounts} {isEn ? 'orphans' : 'huérfanas'}</span>
          </div>
        </div>

        {/* Automatizaciones JML */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
              {isEn ? 'Executed JML Events' : 'Eventos JML Ejecutados'}
            </span>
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
            <span>{kpis.joiners_processed} {isEn ? 'Joiners' : 'Altas'}</span>
            <span>{kpis.movers_processed} {isEn ? 'Movers' : 'Cambios'}</span>
            <span>{kpis.leavers_processed} {isEn ? 'Leavers' : 'Bajas'}</span>
          </div>
        </div>

        {/* Eficiencia y Ahorro Operativo */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
              {isEn ? 'Time Saved (Hypothesis)' : 'Tiempo Ahorrado (Hipótesis)'}
            </span>
            <div className="p-2 rounded-lg bg-purple-500/10 text-purple-400 border border-purple-500/20">
              <Clock className="w-4 h-4" />
            </div>
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">{kpis.hours_saved_hypothesis} hrs</span>
            <span className="text-xs text-slate-400">
              ~{kpis.avg_provisioning_seconds}s {isEn ? 'per workflow' : 'por flujo'}
            </span>
          </div>
          <div className="mt-3 flex items-center gap-2 text-[11px] text-slate-400 border-t border-slate-800/80 pt-2.5">
            <span className="text-cyan-400 font-mono">{isEn ? '1h / event' : '1h / evento'}</span>
            <span>{isEn ? 'configurable hypothesis' : 'hipótesis configurable'}</span>
          </div>
        </div>
      </div>

      {/* Second Row: Connected Systems Health & Department Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Connected Systems Status */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-6">
          <div className="flex items-center justify-between mb-5">
            <div>
              <h3 className="text-sm font-semibold text-white">
                {isEn ? 'Connected IAM Systems' : 'Sistemas IAM Conectados'}
              </h3>
              <p className="text-xs text-slate-400">
                {isEn ? 'Status of identity and provisioning connectors' : 'Estado de los conectores de identidad y aprovisionamiento'}
              </p>
            </div>
            {canManageIAM && (
              <button
                onClick={() => navigate('/integrations')}
                className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center gap-1"
              >
                <span>{isEn ? 'View Configuration' : 'Ver Configuración'}</span>
                <ExternalLink className="w-3 h-3" />
              </button>
            )}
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
                      {sys.type} • {sys.is_simulated ? (isEn ? 'Simulated Mode' : 'Modo Simulado') : (isEn ? 'Cloud Connector' : 'Conector en la Nube')}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-6">
                  <div className="text-right hidden sm:block">
                    <span className="text-xs font-semibold text-slate-200 block">{sys.accounts_managed}</span>
                    <span className="text-[10px] text-slate-500">{isEn ? 'accounts' : 'cuentas'}</span>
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
            <h3 className="text-sm font-semibold text-white">
              {isEn ? 'Department Distribution' : 'Distribución por Área'}
            </h3>
            <p className="text-xs text-slate-400">
              {isEn ? 'Employees per department' : 'Colaboradores por departamento'}
            </p>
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

      {/* Third Row: Active n8n Automation Workflows */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
          <div>
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <h3 className="text-base font-bold text-white tracking-tight">
                {isEn
                  ? 'n8n Automation & Orchestration Workflows (Active Engine)'
                  : 'Flujos de Automatización y Orquestación n8n (Motor Activo)'}
              </h3>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              {isEn
                ? 'Synchronized operational workflows in the n8n engine for the Joiner–Mover–Leaver lifecycle and IAM resilience'
                : 'Workflows sincronizados y operativos en el motor n8n para el ciclo Joiner-Mover-Leaver y resiliencia IAM'}
            </p>
          </div>
          <div className="flex items-center gap-3">
            {canViewPlaybooks && (
              <button
                onClick={() => navigate('/playbooks')}
                className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-500/10 border border-cyan-500/20"
              >
                <span>{isEn ? 'View JML Playbooks' : 'Ver Playbooks JML'}</span>
                <ExternalLink className="w-3 h-3" />
              </button>
            )}
            {canManageIAM && (
              <a
                href="http://localhost:5678"
                target="_blank"
                rel="noreferrer"
                className="text-xs text-slate-300 hover:text-white font-medium flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 border border-slate-700"
              >
                <span>{isEn ? 'n8n Editor (5678)' : 'Editor n8n (5678)'}</span>
                <ExternalLink className="w-3 h-3 text-slate-400" />
              </a>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {n8nWorkflows.map((wf) => {
            const Icon = wf.icon;
            return (
              <div
                key={wf.id}
                className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 hover:border-slate-700 transition flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2.5">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold border ${wf.badgeColor}`}>
                      {wf.file}
                    </span>
                    <span className="flex items-center gap-1 text-[10px] text-emerald-400 font-medium">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                      {isEn ? 'Active' : 'Activo'}
                    </span>
                  </div>

                  <div className="flex items-start gap-3 mt-3">
                    <div className="w-8 h-8 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center text-cyan-400 flex-shrink-0 mt-0.5">
                      <Icon className="w-4 h-4" />
                    </div>
                    <div>
                      <h4 className="text-xs font-bold text-slate-200">{wf.title}</h4>
                      <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">{wf.description}</p>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-800/80 space-y-1.5 text-[10px] font-mono text-slate-400">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">{isEn ? 'Trigger:' : 'Disparador:'}</span>
                    <span className="text-slate-300 truncate max-w-[200px]">{wf.trigger}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">{isEn ? 'Policy:' : 'Normativa:'}</span>
                    <span className="text-cyan-400 font-semibold">{wf.policy}</span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};


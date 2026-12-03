import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  UserCheck,
  ShieldAlert,
  FileCheck2,
  BookOpen,
  Cpu,
  History,
  FileDown,
  Sparkles,
  ShieldCheck,
  LogOut
} from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { useLanguage } from '../../contexts/LanguageContext';

interface SidebarProps {
  pendingApprovalsCount?: number;
}

export const Sidebar: React.FC<SidebarProps> = ({ pendingApprovalsCount = 0 }) => {
  const { user, logout, hasAnyRole, hasPermission } = useAuth();
  const { t, language } = useLanguage();

  const translateRole = (roleName?: string) => {
    if (!roleName) return t('common.user');
    if (language !== 'en') return roleName;
    const map: Record<string, string> = {
      Superadministrador: 'Super Administrator',
      'Administrador IAM': 'IAM Administrator',
      'Analista RR. HH.': 'HR Analyst',
      'Analista RRHH': 'HR Analyst',
      'Operador TI': 'IT Operator',
      Auditor: 'ISO Auditor'
    };
    return map[roleName] || roleName;
  };

  const navItems = [
    { to: '/dashboard', label: t('nav.dashboard'), icon: LayoutDashboard },
    { to: '/employees', label: t('nav.employees'), icon: Users, permission: 'employees:read' },
    { to: '/hr-events', label: t('nav.hr_events'), icon: UserCheck, permission: 'hr_events:read' },
    {
      to: '/approvals',
      label: t('nav.approvals'),
      icon: FileCheck2,
      permission: 'approvals:read',
      badge: pendingApprovalsCount > 0 ? pendingApprovalsCount : undefined
    },
    {
      to: '/playbooks',
      label: t('nav.playbooks'),
      icon: BookOpen,
      roles: ['Superadministrador', 'Administrador IAM', 'Operador TI', 'Auditor']
    },
    {
      to: '/integrations',
      label: t('nav.integrations'),
      icon: Cpu,
      roles: ['Superadministrador', 'Administrador IAM']
    },
    { to: '/audit', label: t('nav.audit'), icon: History, permission: 'audit:read' },
    { to: '/incidents', label: t('nav.incidents'), icon: ShieldAlert, permission: 'incidents:read' },
    { to: '/reports', label: t('nav.reports'), icon: FileDown, permission: 'reports:read' },
    { to: '/ai-assistant', label: t('nav.ai_assistant'), icon: Sparkles, highlight: true, permission: 'ai:read' }
  ];

  const visibleNavItems = navItems.filter((item) => {
    if (item.permission && !hasPermission(item.permission)) return false;
    if (item.roles && !hasAnyRole(item.roles)) return false;
    return true;
  });

  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col h-screen select-none transition-colors duration-200">
      {/* Brand Header */}
      <div className="h-16 flex items-center px-6 gap-3 border-b border-slate-800 bg-slate-950/40">
        <div className="keep-white w-9 h-9 rounded-lg bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center text-white shadow-lg shadow-cyan-500/20">
          <ShieldCheck className="w-5 h-5" />
        </div>
        <div>
          <h1 className="font-bold text-sm tracking-wide text-white leading-none">{t('brand.title')}</h1>
          <span className="text-[10px] text-cyan-400 font-medium tracking-wider">{t('brand.subtitle')}</span>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {visibleNavItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                isActive
                  ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-sm'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
              } ${item.highlight ? 'border border-purple-500/30 bg-purple-500/5 text-purple-300' : ''}`
            }
          >
            <div className="flex items-center gap-3">
              <item.icon className="w-4 h-4 flex-shrink-0" />
              <span>{item.label}</span>
            </div>
            {item.badge !== undefined && (
              <span className="px-2 py-0.5 text-xs font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded-full animate-pulse">
                {item.badge}
              </span>
            )}
          </NavLink>
        ))}
      </nav>

      {/* User Footer */}
      <div className="p-4 border-t border-slate-800 bg-slate-950/60">
        <div className="flex items-center justify-between mb-2">
          <div className="overflow-hidden">
            <p className="text-xs font-semibold text-slate-200 truncate">{user?.full_name || user?.username}</p>
            <span className="inline-block text-[10px] font-medium px-2 py-0.5 mt-0.5 rounded bg-slate-800 text-cyan-400 border border-slate-700">
              {translateRole(user?.roles?.[0]?.name)}
            </span>
          </div>
          <button
            onClick={logout}
            title={t('common.logout')}
            className="p-1.5 rounded-lg hover:bg-rose-500/10 text-slate-400 hover:text-rose-400 transition"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
        <div className="flex items-center gap-2 mt-2 pt-2 border-t border-slate-800/80">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          <span className="text-[10px] text-slate-400">{t('brand.guard_active')}</span>
        </div>
      </div>
    </aside>
  );
};

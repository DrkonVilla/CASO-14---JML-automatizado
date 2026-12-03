import React, { useState, useEffect } from 'react';
import { History, Compass, Filter } from 'lucide-react';
import { ApiService } from '../services/api';
import { AuditLog, ModuleAccessLog } from '../types';
import { useLanguage } from '../contexts/LanguageContext';

const ACTION_FILTERS = [
  '',
  'AI_VOICE_COMMAND',
  'AI_CHAT_QUERY',
  'THEME_CHANGE',
  'LANGUAGE_CHANGE',
  'LOGIN',
  'LOGOUT',
  'HR_EVENT_CREATED',
  'HR_EVENT_EXECUTED',
  'APPROVAL_DECISION'
];

export const AuditLogs: React.FC = () => {
  const { t, language } = useLanguage();
  const [tab, setTab] = useState<'ACTIONS' | 'NAVIGATION'>('ACTIONS');
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [navLogs, setNavLogs] = useState<ModuleAccessLog[]>([]);
  const [actionFilter, setActionFilter] = useState('');
  const [loading, setLoading] = useState(true);

  const loadLogs = async () => {
    try {
      setLoading(true);
      if (tab === 'ACTIONS') {
        const res = await ApiService.getAuditLogs(actionFilter || undefined);
        setLogs(res);
      } else {
        const res = await ApiService.getModuleAccessHistory();
        setNavLogs(res);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tab, actionFilter]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">{t('audit.title')}</h2>
          <p className="text-xs text-slate-400 mt-1">{t('audit.subtitle')}</p>
        </div>

        {tab === 'ACTIONS' && (
          <div className="flex items-center gap-2">
            <Filter className="w-3.5 h-3.5 text-slate-400" />
            <select
              value={actionFilter}
              onChange={(e) => setActionFilter(e.target.value)}
              className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
            >
              {ACTION_FILTERS.map((af) => (
                <option key={af || 'ALL'} value={af}>
                  {af || t('audit.filter.all')}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* View Switcher */}
      <div className="flex flex-wrap gap-3 border-b border-slate-800 pb-3">
        <button
          onClick={() => setTab('ACTIONS')}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold transition ${
            tab === 'ACTIONS'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-sm'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <History className="w-4 h-4" />
          <span>{t('audit.tab.actions')}</span>
        </button>

        <button
          onClick={() => setTab('NAVIGATION')}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold transition ${
            tab === 'NAVIGATION'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-sm'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Compass className="w-4 h-4" />
          <span>{t('audit.tab.navigation')}</span>
        </button>
      </div>

      {/* Actions Table */}
      {tab === 'ACTIONS' ? (
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                <tr>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.datetime')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.user_role')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.action')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.resource')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.correlation')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.status')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80">
                {!loading && logs.length === 0 && (
                  <tr>
                    <td colSpan={6} className="px-5 py-8 text-center text-slate-500">
                      {t('audit.empty')}
                    </td>
                  </tr>
                )}
                {logs.map((l) => (
                  <tr key={l.id} className="hover:bg-slate-800/40 transition">
                    <td className="px-5 py-3.5 font-mono text-slate-400 text-[11px]">
                      {new Date(l.timestamp).toLocaleString()}
                    </td>
                    <td className="px-5 py-3.5">
                      <span className="font-semibold text-slate-100 block">{l.username || 'Sistema'}</span>
                      <span className="text-[10px] text-cyan-400">{l.role_name || 'N/A'}</span>
                    </td>
                    <td className="px-5 py-3.5">
                      <span className="font-mono text-[11px] text-cyan-300 block">{l.action}</span>
                      {l.details && Object.keys(l.details).length > 0 && (
                        <span className="text-[10px] text-slate-500 block max-w-xs truncate">
                          {JSON.stringify(l.details)}
                        </span>
                      )}
                    </td>
                    <td className="px-5 py-3.5">
                      <span className="font-mono text-[10px] bg-slate-950 px-2 py-0.5 rounded border border-slate-800 text-slate-300">
                        {l.resource}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 font-mono text-[10px] text-slate-500">
                      {l.correlation_id || 'N/A'}
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={`px-2 py-0.5 text-[10px] font-bold rounded-full inline-block border ${
                          l.status === 'SUCCESS'
                            ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                            : 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                        }`}
                      >
                        {l.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        /* Navigation Logs Table */
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                <tr>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.datetime')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.module')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.action')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.duration')}</th>
                  <th className="px-5 py-3.5 font-semibold">{t('audit.col.session')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80">
                {navLogs.map((nl) => (
                  <tr key={nl.id} className="hover:bg-slate-800/40 transition">
                    <td className="px-5 py-3.5 font-mono text-slate-400 text-[11px]">
                      {new Date(nl.timestamp).toLocaleString()}
                    </td>
                    <td className="px-5 py-3.5">
                      <span className="font-semibold text-cyan-400 uppercase text-[11px] font-mono">
                        {nl.module_name}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={`px-2 py-0.5 text-[10px] font-bold rounded-full inline-block border ${
                          nl.action === 'ENTER'
                            ? 'bg-blue-500/10 text-blue-400 border-blue-500/20'
                            : 'bg-purple-500/10 text-purple-400 border-purple-500/20'
                        }`}
                      >
                        {nl.action}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 font-mono text-slate-300">
                      {nl.duration_seconds > 0
                        ? `${nl.duration_seconds} ${language === 'en' ? 'sec' : 'segundos'}`
                        : language === 'en'
                        ? 'Immediate entry'
                        : 'Ingreso inmediato'}
                    </td>
                    <td className="px-5 py-3.5 font-mono text-slate-500 text-[11px]">
                      {nl.ip_address || '127.0.0.1'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

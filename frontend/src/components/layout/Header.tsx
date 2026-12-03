import React from 'react';
import { useLocation } from 'react-router-dom';
import { Shield, RefreshCw, Sun, Moon, Languages } from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';
import { useLanguage } from '../../contexts/LanguageContext';

interface HeaderProps {
  onRefresh?: () => void;
  isRefreshing?: boolean;
}

const ROUTE_KEY_MAP: Record<string, string> = {
  '/dashboard': 'dashboard',
  '/employees': 'employees',
  '/hr-events': 'hr_events',
  '/approvals': 'approvals',
  '/playbooks': 'playbooks',
  '/integrations': 'integrations',
  '/audit': 'audit',
  '/incidents': 'incidents',
  '/reports': 'reports',
  '/ai-assistant': 'ai_assistant'
};

export const Header: React.FC<HeaderProps> = ({ onRefresh, isRefreshing = false }) => {
  const location = useLocation();
  const { isDark, toggleTheme } = useTheme();
  const { language, toggleLanguage, t } = useLanguage();

  const routeKey = ROUTE_KEY_MAP[location.pathname] || 'dashboard';
  const title = t(`header.title.${routeKey}`);
  const subtitle = t(`header.subtitle.${routeKey}`);

  return (
    <header className="h-16 bg-slate-900/80 backdrop-blur-md border-b border-slate-800 px-6 flex items-center justify-between sticky top-0 z-10 transition-colors duration-200">
      <div className="min-w-0 pr-4">
        <h2 className="text-base font-semibold text-white tracking-tight truncate">{title}</h2>
        <p className="text-xs text-slate-400 truncate">{subtitle}</p>
      </div>

      <div className="flex items-center gap-2.5 flex-shrink-0">
        {/* Environment Badge */}
        <div className="hidden xl:flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-950 border border-slate-800 text-xs">
          <Shield className="w-3.5 h-3.5 text-cyan-400" />
          <span className="text-slate-400">{t('common.environment_active')}</span>
          <span className="font-semibold text-emerald-400">{t('common.simulated_mode')}</span>
        </div>

        {/* Bilingual ES/EN Switcher */}
        <button
          type="button"
          onClick={() => toggleLanguage('manual')}
          title={t('common.switch_language')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition border border-slate-700"
        >
          <Languages className="w-3.5 h-3.5 text-cyan-400" />
          <span>{language === 'es' ? 'ES' : 'EN'}</span>
          <span className="text-[10px] text-slate-400">→ {language === 'es' ? 'EN' : 'ES'}</span>
        </button>

        {/* Light / Dark Mode Switcher */}
        <button
          type="button"
          onClick={() => toggleTheme('manual')}
          title={isDark ? t('common.switch_to_light') : t('common.switch_to_dark')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition border border-slate-700"
        >
          {isDark ? (
            <>
              <Sun className="w-3.5 h-3.5 text-amber-400" />
              <span className="hidden sm:inline">{t('common.light_mode')}</span>
            </>
          ) : (
            <>
              <Moon className="w-3.5 h-3.5 text-indigo-500" />
              <span className="hidden sm:inline">{t('common.dark_mode')}</span>
            </>
          )}
        </button>

        {onRefresh && (
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition border border-slate-700"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-cyan-400' : ''}`} />
            <span className="hidden md:inline">{t('common.sync')}</span>
          </button>
        )}
      </div>
    </header>
  );
};

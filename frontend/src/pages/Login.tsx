import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';
import { useLanguage } from '../contexts/LanguageContext';
import { ShieldCheck, Lock, User, AlertCircle, KeyRound, Sparkles, Sun, Moon, Languages } from 'lucide-react';

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const { isDark, toggleTheme } = useTheme();
  const { language, toggleLanguage, t } = useLanguage();
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('Admin123!');
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);
    try {
      await login(username, password);
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.message || t('login.error_default'));
    } finally {
      setIsLoading(false);
    }
  };

  const setRoleCredentials = (u: string, p: string) => {
    setUsername(u);
    setPassword(p);
  };

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col justify-center items-center px-4 relative overflow-hidden transition-colors duration-200">
      {/* Top-right Theme & Language Switchers */}
      <div className="absolute top-5 right-5 z-20 flex items-center gap-2">
        <button
          type="button"
          onClick={() => toggleLanguage('manual')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-200 text-xs font-semibold border border-slate-700 transition shadow"
        >
          <Languages className="w-3.5 h-3.5 text-cyan-400" />
          <span>{language === 'es' ? 'ES → EN' : 'EN → ES'}</span>
        </button>
        <button
          type="button"
          onClick={() => toggleTheme('manual')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-200 text-xs font-medium border border-slate-700 transition shadow"
        >
          {isDark ? <Sun className="w-3.5 h-3.5 text-amber-400" /> : <Moon className="w-3.5 h-3.5 text-indigo-500" />}
          <span>{isDark ? t('common.light_mode') : t('common.dark_mode')}</span>
        </button>
      </div>

      {/* Background glow effects */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute bottom-1/4 left-1/3 w-80 h-80 bg-blue-600/10 rounded-full blur-3xl pointer-events-none" />

      <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-8 relative z-10 backdrop-blur-xl">
        <div className="flex flex-col items-center mb-8">
          <div className="keep-white w-14 h-14 rounded-2xl bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center text-white shadow-xl shadow-cyan-500/20 mb-3">
            <ShieldCheck className="w-8 h-8" />
          </div>
          <h1 className="text-xl font-bold text-white tracking-wide">{t('login.title')}</h1>
          <p className="text-xs text-slate-400 mt-1 text-center">{t('login.subtitle')}</p>
        </div>

        {error && (
          <div className="mb-6 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">{t('login.username')}</label>
            <div className="relative">
              <User className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition"
                placeholder={t('login.username_placeholder')}
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">{t('login.password')}</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition"
                placeholder="••••••••"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="keep-white w-full mt-2 py-3 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white font-medium text-sm rounded-lg shadow-lg shadow-cyan-600/20 transition flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {isLoading ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>{t('login.authenticating')}</span>
              </>
            ) : (
              <>
                <KeyRound className="w-4 h-4" />
                <span>{t('login.submit')}</span>
              </>
            )}
          </button>
        </form>

        {/* Quick Demo Credentials */}
        <div className="mt-8 pt-6 border-t border-slate-800/80">
          <p className="text-[11px] font-medium text-slate-400 mb-2.5 flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
            <span>{t('login.quick_roles')}</span>
          </p>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <button
              type="button"
              onClick={() => setRoleCredentials('admin', 'Admin123!')}
              className="p-2 rounded bg-slate-800/60 hover:bg-slate-800 text-left border border-slate-700/60 transition"
            >
              <span className="font-semibold text-cyan-400 block">{t('login.role.superadmin')}</span>
              <span className="text-[10px] text-slate-400">admin / Admin123!</span>
            </button>
            <button
              type="button"
              onClick={() => setRoleCredentials('iam_admin', 'Admin123!')}
              className="p-2 rounded bg-slate-800/60 hover:bg-slate-800 text-left border border-slate-700/60 transition"
            >
              <span className="font-semibold text-blue-400 block">{t('login.role.iam')}</span>
              <span className="text-[10px] text-slate-400">iam_admin</span>
            </button>
            <button
              type="button"
              onClick={() => setRoleCredentials('rrhh_user', 'Admin123!')}
              className="p-2 rounded bg-slate-800/60 hover:bg-slate-800 text-left border border-slate-700/60 transition"
            >
              <span className="font-semibold text-amber-400 block">{t('login.role.hr')}</span>
              <span className="text-[10px] text-slate-400">rrhh_user</span>
            </button>
            <button
              type="button"
              onClick={() => setRoleCredentials('auditor_user', 'Admin123!')}
              className="p-2 rounded bg-slate-800/60 hover:bg-slate-800 text-left border border-slate-700/60 transition"
            >
              <span className="font-semibold text-emerald-400 block">{t('login.role.auditor')}</span>
              <span className="text-[10px] text-slate-400">auditor_user</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

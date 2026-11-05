import React from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Bell, ShieldCheck, Terminal, Clock, RefreshCw } from 'lucide-react';

interface HeaderProps {
  onRefresh?: () => void;
  isRefreshing?: boolean;
}

export const Header: React.FC<HeaderProps> = ({ onRefresh, isRefreshing = false }) => {
  const { user } = useAuth();
  const sessionId = localStorage.getItem('jml_session_id') || 'sess_active';

  return (
    <header className="h-16 bg-slate-900/80 backdrop-blur-md border-b border-slate-800 px-8 flex items-center justify-between sticky top-0 z-20">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 px-3 py-1 bg-slate-800/80 border border-slate-700/60 rounded-full text-xs text-slate-300">
          <Terminal className="w-3.5 h-3.5 text-cyan-400" />
          <span>Sesión Segura:</span>
          <span className="font-mono text-cyan-300 font-semibold">{sessionId.slice(0, 16)}...</span>
        </div>

        <div className="hidden md:flex items-center gap-2 px-3 py-1 bg-slate-800/50 border border-slate-700/40 rounded-full text-xs text-slate-400">
          <Clock className="w-3.5 h-3.5 text-slate-400" />
          <span>Políticas ISO/IEC 27001:2022 A.5.15 / A.5.16 / A.5.18</span>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {onRefresh && (
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className={`p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition flex items-center gap-2 text-xs font-medium border border-slate-700 ${
              isRefreshing ? 'opacity-60 cursor-not-allowed' : ''
            }`}
            title="Sincronizar datos"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-cyan-400' : ''}`} />
            <span className="hidden sm:inline">Sincronizar</span>
          </button>
        )}

        <div className="flex items-center gap-3 pl-4 border-l border-slate-800">
          <div className="text-right">
            <span className="text-xs font-semibold text-slate-200 block">{user?.full_name}</span>
            <span className="text-[10px] text-emerald-400 font-medium">Autenticado con MFA</span>
          </div>
          <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center font-bold text-xs text-cyan-400">
            {user?.full_name?.charAt(0) || user?.username?.charAt(0) || 'U'}
          </div>
        </div>
      </div>
    </header>
  );
};


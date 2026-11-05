import React, { useState, useEffect } from 'react';
import { Outlet, Navigate } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { NavigationTracker } from '../common/NavigationTracker';
import { useAuth } from '../../contexts/AuthContext';
import { ApiService } from '../../services/api';

export const Layout: React.FC = () => {
  const { isAuthenticated, isLoading } = useAuth();
  const [pendingApprovalsCount, setPendingApprovalsCount] = useState<number>(0);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);

  const fetchBadgeCounts = async () => {
    try {
      setIsRefreshing(true);
      const approvals = await ApiService.getApprovals('PENDING');
      setPendingApprovalsCount(approvals.length);
    } catch {
      // Ignored
    } finally {
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    if (isAuthenticated) {
      fetchBadgeCounts();
      const interval = setInterval(fetchBadgeCounts, 30000); // Poll every 30s for real-time alerts
      return () => clearInterval(interval);
    }
  }, [isAuthenticated]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-400">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-xs font-mono tracking-wider">VERIFICANDO CREDENCIALES ZERO TRUST...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="flex h-screen bg-slate-950 overflow-hidden">
      <NavigationTracker />
      <Sidebar pendingApprovalsCount={pendingApprovalsCount} />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header onRefresh={fetchBadgeCounts} isRefreshing={isRefreshing} />
        <main className="flex-1 overflow-y-auto p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
};


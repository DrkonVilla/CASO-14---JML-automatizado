import React, { useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';
import { ApiService } from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';

export const NavigationTracker: React.FC = () => {
  const location = useLocation();
  const { isAuthenticated } = useAuth();
  const currentModuleRef = useRef<string>('');
  const entryTimeRef = useRef<number>(Date.now());

  useEffect(() => {
    if (!isAuthenticated) return;

    // Determine module from path
    const path = location.pathname;
    let moduleName = 'dashboard';
    if (path.includes('/employees')) moduleName = 'employees';
    else if (path.includes('/hr-events')) moduleName = 'hr_events';
    else if (path.includes('/provisioning')) moduleName = 'provisioning';
    else if (path.includes('/approvals')) moduleName = 'approvals';
    else if (path.includes('/playbooks')) moduleName = 'playbooks';
    else if (path.includes('/integrations')) moduleName = 'integrations';
    else if (path.includes('/audit')) moduleName = 'audit';
    else if (path.includes('/incidents')) moduleName = 'incidents';
    else if (path.includes('/reports')) moduleName = 'reports';
    else if (path.includes('/ai-assistant')) moduleName = 'ai_assistant';

    // Log EXIT for previous module if it existed
    if (currentModuleRef.current && currentModuleRef.current !== moduleName) {
      const durationSeconds = Math.round((Date.now() - entryTimeRef.current) / 1000);
      ApiService.trackNavigation(currentModuleRef.current, 'EXIT', durationSeconds);
    }

    // Set new module and log ENTER
    currentModuleRef.current = moduleName;
    entryTimeRef.current = Date.now();
    ApiService.trackNavigation(moduleName, 'ENTER', 0);

    return () => {
      // On unmount/leaving
      if (currentModuleRef.current) {
        const durationSeconds = Math.round((Date.now() - entryTimeRef.current) / 1000);
        ApiService.trackNavigation(currentModuleRef.current, 'EXIT', durationSeconds);
      }
    };
  }, [location.pathname, isAuthenticated]);

  return null;
};


import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Layout } from './components/layout/Layout';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { Employees } from './pages/Employees';
import { HREvents } from './pages/HREvents';
import { Approvals } from './pages/Approvals';
import { Playbooks } from './pages/Playbooks';
import { Integrations } from './pages/Integrations';
import { AuditLogs } from './pages/AuditLogs';
import { Incidents } from './pages/Incidents';
import { Reports } from './pages/Reports';
import { AIAssistant } from './pages/AIAssistant';

const ProtectedRoute: React.FC<{
  permission?: string;
  roles?: string[];
  children: React.ReactNode;
}> = ({ permission, roles, children }) => {
  const { hasPermission, hasAnyRole } = useAuth();

  if (permission && !hasPermission(permission)) {
    return <Navigate to="/dashboard" replace />;
  }
  if (roles && !hasAnyRole(roles)) {
    return <Navigate to="/dashboard" replace />;
  }
  return <>{children}</>;
};

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route
              path="employees"
              element={
                <ProtectedRoute permission="employees:read">
                  <Employees />
                </ProtectedRoute>
              }
            />
            <Route
              path="hr-events"
              element={
                <ProtectedRoute permission="hr_events:read">
                  <HREvents />
                </ProtectedRoute>
              }
            />
            <Route
              path="approvals"
              element={
                <ProtectedRoute permission="approvals:read">
                  <Approvals />
                </ProtectedRoute>
              }
            />
            <Route
              path="playbooks"
              element={
                <ProtectedRoute roles={['Superadministrador', 'Administrador IAM', 'Operador TI', 'Auditor']}>
                  <Playbooks />
                </ProtectedRoute>
              }
            />
            <Route
              path="integrations"
              element={
                <ProtectedRoute roles={['Superadministrador', 'Administrador IAM']}>
                  <Integrations />
                </ProtectedRoute>
              }
            />
            <Route
              path="audit"
              element={
                <ProtectedRoute permission="audit:read">
                  <AuditLogs />
                </ProtectedRoute>
              }
            />
            <Route
              path="incidents"
              element={
                <ProtectedRoute permission="incidents:read">
                  <Incidents />
                </ProtectedRoute>
              }
            />
            <Route
              path="reports"
              element={
                <ProtectedRoute permission="reports:read">
                  <Reports />
                </ProtectedRoute>
              }
            />
            <Route
              path="ai-assistant"
              element={
                <ProtectedRoute permission="ai:read">
                  <AIAssistant />
                </ProtectedRoute>
              }
            />
          </Route>

          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
};
export default App;


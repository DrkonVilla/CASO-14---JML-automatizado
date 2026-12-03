import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { LanguageProvider } from './contexts/LanguageContext';
import { Layout } from './components/layout/Layout';

// Pages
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

export default function App() {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<Login />} />

              <Route path="/" element={<Layout />}>
                <Route index element={<Navigate to="/dashboard" replace />} />
                <Route path="dashboard" element={<Dashboard />} />
                <Route path="employees" element={<Employees />} />
                <Route path="hr-events" element={<HREvents />} />
                <Route path="approvals" element={<Approvals />} />
                <Route path="playbooks" element={<Playbooks />} />
                <Route path="integrations" element={<Integrations />} />
                <Route path="audit" element={<AuditLogs />} />
                <Route path="incidents" element={<Incidents />} />
                <Route path="reports" element={<Reports />} />
                <Route path="ai-assistant" element={<AIAssistant />} />
              </Route>

              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}

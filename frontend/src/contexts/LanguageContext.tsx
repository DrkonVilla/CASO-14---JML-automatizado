import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { ApiService } from '../services/api';

export type Language = 'es' | 'en';
export type LangChangeSource = 'manual' | 'voice' | 'chatbot';

const translations: Record<Language, Record<string, string>> = {
  es: {
    // Brand & Common
    'brand.title': 'JML SECURITY',
    'brand.subtitle': 'ISO 27001 AUTOMATION',
    'brand.guard_active': 'Zero Trust Guard: Activo',
    'common.verifying': 'VERIFICANDO CREDENCIALES ZERO TRUST...',
    'common.loading_metrics': 'CARGANDO MÉTRICAS JML Y CONCILIACIÓN...',
    'common.sync': 'Sincronizar',
    'common.logout': 'Cerrar sesión',
    'common.user': 'Usuario',
    'common.dark_mode': 'Modo Oscuro',
    'common.light_mode': 'Modo Claro',
    'common.language_label': 'ES / EN',
    'common.switch_to_light': 'Cambiar a Modo Claro',
    'common.switch_to_dark': 'Cambiar a Modo Oscuro',
    'common.switch_language': 'Cambiar idioma (Español / Inglés)',
    'common.environment_active': 'Entorno Activo:',
    'common.simulated_mode': 'Modo Simulado IAM',

    // Sidebar Navigation
    'nav.dashboard': 'Dashboard Ejecutivo',
    'nav.employees': 'Colaboradores RRHH',
    'nav.hr_events': 'Eventos JML (Ciclo)',
    'nav.approvals': 'Aprobaciones',
    'nav.playbooks': 'Playbooks JML',
    'nav.integrations': 'Integraciones IAM',
    'nav.audit': 'Auditoría y Bitácora',
    'nav.incidents': 'Gestión de Incidencias',
    'nav.reports': 'Reportes y Evidencia',
    'nav.ai_assistant': 'Asistente IA Gemini',

    // Header Titles
    'header.title.dashboard': 'Panel de Control y Postura JML',
    'header.subtitle.dashboard': 'Visibilidad integral de identidades, eventos y cumplimiento ISO 27001',
    'header.title.employees': 'Directorio de Colaboradores (RR. HH.)',
    'header.subtitle.employees': 'Fuente autoritativa de identidad corporativa y puestos',
    'header.title.hr_events': 'Gestión de Eventos JML',
    'header.subtitle.hr_events': 'Aprovisionamiento Joiner, Cambio Diferencial Mover y Baja Leaver',
    'header.title.approvals': 'Bandeja de Aprobaciones de Acceso',
    'header.subtitle.approvals': 'Control de segregación de funciones y autorización RBAC',
    'header.title.playbooks': 'Playbooks Operativos y Automatización',
    'header.subtitle.playbooks': 'Flujos estándar en n8n y políticas de mínimo privilegio',
    'header.title.integrations': 'Integraciones y Conectores IAM',
    'header.subtitle.integrations': 'Microsoft Entra ID, Active Directory, Google Workspace y ERP',
    'header.title.audit': 'Auditoría y Bitácora Forense',
    'header.subtitle.audit': 'Trazabilidad no repudiable de operaciones, voz, tema, idioma y navegación',
    'header.title.incidents': 'Gestión de Incidencias de Identidad',
    'header.subtitle.incidents': 'Investigación y remediación de cuentas huérfanas o accesos residuales',
    'header.title.reports': 'Reportes de Cumplimiento y Evidencias',
    'header.subtitle.reports': 'Exportación profesional en PDF, DOCX y XLSX para auditoría ISO 27001',
    'header.title.ai_assistant': 'Asistente IA Gemini (Voz y Escritura)',
    'header.subtitle.ai_assistant': 'Comandos por voz/texto, detección de anomalías y guía ISO/IEC 27001',

    // Login Page
    'login.title': 'JML SECURITY PLATFORM',
    'login.subtitle': 'Automatización y Auditoría del Ciclo de Vida de Accesos (ISO 27001)',
    'login.username': 'Usuario',
    'login.username_placeholder': 'Ej. admin',
    'login.password': 'Contraseña',
    'login.submit': 'Iniciar Sesión Segura',
    'login.authenticating': 'Autenticando...',
    'login.quick_roles': 'Accesos rápidos de prueba (Roles RBAC):',
    'login.role.superadmin': 'Superadministrador',
    'login.role.iam': 'Admin IAM',
    'login.role.hr': 'Analista RR. HH.',
    'login.role.auditor': 'Auditor ISO',
    'login.error_default': 'Error al autenticar credenciales.',

    // Audit Logs Page
    'audit.title': 'Bitácora Integral de Auditoría',
    'audit.subtitle': 'Trazabilidad no repudiable alineada con ISO/IEC 27001:2022 A.8.15 y A.8.16',
    'audit.tab.actions': 'Operaciones y Cambios Confirmados (Backend)',
    'audit.tab.navigation': 'Navegación e Ingreso a Módulos (Frontend)',
    'audit.filter.all': 'Todas las acciones',
    'audit.col.datetime': 'Fecha / Hora',
    'audit.col.user_role': 'Usuario y Rol',
    'audit.col.action': 'Acción',
    'audit.col.resource': 'Recurso',
    'audit.col.correlation': 'Correlativo',
    'audit.col.status': 'Estado',
    'audit.col.module': 'Módulo',
    'audit.col.duration': 'Duración (s)',
    'audit.col.session': 'Sesión / IP',
    'audit.empty': 'No se encontraron registros para el filtro actual.',

    // AI Assistant & Voice Chatbot
    'ai.title': 'Asistente IA Gemini de Ciberseguridad',
    'ai.subtitle': 'Motor Google Gemini con comandos por voz/escritura, detección heurística y RAG ISO 27001',
    'ai.guardrail': 'Guardrail Zero Trust: Ejecuta preferencias UI (tema, idioma, navegación) y análisis consultivo — jamás altera privilegios IAM.',
    'ai.tab.anomalies': 'Detector de Anomalías IAM',
    'ai.tab.assistant': 'Chatbot Gemini (Voz y Texto)',
    'ai.scan.title': 'Análisis Heurístico de Desviaciones de Acceso',
    'ai.scan.desc': 'Inspecciona registros de eventos de RR. HH. y aprovisionamiento en busca de acumulación de privilegios (privilege creep) o cuentas activas post-salida.',
    'ai.scan.btn': 'Iniciar Escaneo',
    'ai.scan.running': 'Analizando...',
    'ai.scan.days7': 'Últimos 7 días',
    'ai.scan.days30': 'Últimos 30 días',
    'ai.scan.days90': 'Últimos 90 días',
    'ai.chat.welcome': 'Hola, soy el Asistente IA de JML Security impulsado por Google Gemini. Puedes hablarme por micrófono o escribir órdenes como "Modo oscuro", "Modo claro", "Cambia a inglés", "Ir a auditoría" o consultar sobre ISO 27001 y playbooks JML.',
    'ai.chat.placeholder': 'Escribe o dicta: "Modo claro", "Cambia a inglés", "Ir a auditoría"...',
    'ai.chat.send': 'Enviar',
    'ai.chat.listening': 'Escuchando tu voz...',
    'ai.chat.thinking': 'Consultando Google Gemini y políticas ISO 27001...',
    'ai.chat.mic_start': 'Hablar por micrófono',
    'ai.chat.mic_stop': 'Detener micrófono',
    'ai.chat.mic_unsupported': 'Tu navegador no soporta reconocimiento de voz Web Speech API. Usa Chrome o Edge.',
    'ai.chat.tts_on': 'Voz de respuesta activada',
    'ai.chat.tts_off': 'Voz de respuesta silenciada',
    'ai.chat.you': 'TÚ',
    'ai.chat.sources': 'Fuentes',
    'ai.chat.actions_executed': 'Acciones ejecutadas',
    'ai.widget.title': 'Asistente Gemini Voz',
    'ai.widget.subtitle': 'Control UI por voz/texto + ISO 27001',
    'ai.widget.quick_dark': 'Modo oscuro',
    'ai.widget.quick_light': 'Modo claro',
    'ai.widget.quick_en': 'Cambia a inglés',
    'ai.widget.quick_es': 'Cambia a español',
    'ai.widget.quick_audit': 'Ir a auditoría',

    // Dashboard Highlights
    'dash.title': 'Centro de Operaciones JML & Postura Zero Trust',
    'dash.subtitle': 'Monitoreo en tiempo real del ciclo de vida Joiner–Mover–Leaver y cumplimiento ISO/IEC 27001:2022',
    'dash.kpi.employees': 'Colaboradores Activos',
    'dash.kpi.pending_events': 'Eventos JML Pendientes',
    'dash.kpi.orphan': 'Cuentas Huérfanas',
    'dash.kpi.compliance': 'Cumplimiento PoLP',
  },
  en: {
    // Brand & Common
    'brand.title': 'JML SECURITY',
    'brand.subtitle': 'ISO 27001 AUTOMATION',
    'brand.guard_active': 'Zero Trust Guard: Active',
    'common.verifying': 'VERIFYING ZERO TRUST CREDENTIALS...',
    'common.loading_metrics': 'LOADING JML METRICS & RECONCILIATION...',
    'common.sync': 'Sync',
    'common.logout': 'Sign out',
    'common.user': 'User',
    'common.dark_mode': 'Dark Mode',
    'common.light_mode': 'Light Mode',
    'common.language_label': 'EN / ES',
    'common.switch_to_light': 'Switch to Light Mode',
    'common.switch_to_dark': 'Switch to Dark Mode',
    'common.switch_language': 'Switch language (English / Spanish)',
    'common.environment_active': 'Active Environment:',
    'common.simulated_mode': 'Simulated IAM Mode',

    // Sidebar Navigation
    'nav.dashboard': 'Executive Dashboard',
    'nav.employees': 'HR Directory',
    'nav.hr_events': 'JML Lifecycle Events',
    'nav.approvals': 'Approvals Queue',
    'nav.playbooks': 'JML Playbooks',
    'nav.integrations': 'IAM Integrations',
    'nav.audit': 'Audit & Activity Log',
    'nav.incidents': 'Security Incidents',
    'nav.reports': 'Compliance Reports',
    'nav.ai_assistant': 'Gemini AI Assistant',

    // Header Titles
    'header.title.dashboard': 'JML Operations & Security Posture',
    'header.subtitle.dashboard': 'End-to-end visibility of identities, lifecycle events, and ISO 27001 compliance',
    'header.title.employees': 'Employee Directory (HR Source)',
    'header.subtitle.employees': 'Authoritative corporate identity and role directory',
    'header.title.hr_events': 'JML Lifecycle Event Management',
    'header.subtitle.hr_events': 'Joiner provisioning, differential Mover updates, and Leaver revocation',
    'header.title.approvals': 'Access Approvals Queue',
    'header.subtitle.approvals': 'Segregation of duties and RBAC authorization workflows',
    'header.title.playbooks': 'Operational Playbooks & Automation',
    'header.subtitle.playbooks': 'Standard n8n workflows and Principle of Least Privilege policies',
    'header.title.integrations': 'IAM Integrations & Connectors',
    'header.subtitle.integrations': 'Microsoft Entra ID, Active Directory, Google Workspace & ERP',
    'header.title.audit': 'Forensic Audit & Usage Log',
    'header.subtitle.audit': 'Non-repudiable traceability of operations, voice commands, theme, language & navigation',
    'header.title.incidents': 'Identity Security Incidents',
    'header.subtitle.incidents': 'Investigation and remediation of orphan accounts or residual privileges',
    'header.title.reports': 'Compliance Reports & Evidence',
    'header.subtitle.reports': 'Executive PDF, DOCX, and XLSX exports for ISO 27001 audits',
    'header.title.ai_assistant': 'Gemini AI Assistant (Voice & Text)',
    'header.subtitle.ai_assistant': 'Voice/text UI commands, anomaly scanning, and ISO/IEC 27001 guidance',

    // Login Page
    'login.title': 'JML SECURITY PLATFORM',
    'login.subtitle': 'Identity Lifecycle Automation & Audit Platform (ISO 27001)',
    'login.username': 'Username',
    'login.username_placeholder': 'e.g. admin',
    'login.password': 'Password',
    'login.submit': 'Secure Sign In',
    'login.authenticating': 'Authenticating...',
    'login.quick_roles': 'Quick test credentials (RBAC Roles):',
    'login.role.superadmin': 'Super Administrator',
    'login.role.iam': 'IAM Admin',
    'login.role.hr': 'HR Analyst',
    'login.role.auditor': 'ISO Auditor',
    'login.error_default': 'Failed to authenticate credentials.',

    // Audit Logs Page
    'audit.title': 'Comprehensive System Audit Log',
    'audit.subtitle': 'Non-repudiable traceability aligned with ISO/IEC 27001:2022 A.8.15 & A.8.16',
    'audit.tab.actions': 'Confirmed Operations & System Events (Backend)',
    'audit.tab.navigation': 'Module Navigation & Access History (Frontend)',
    'audit.filter.all': 'All actions',
    'audit.col.datetime': 'Date / Time',
    'audit.col.user_role': 'User & Role',
    'audit.col.action': 'Action',
    'audit.col.resource': 'Resource',
    'audit.col.correlation': 'Correlation ID',
    'audit.col.status': 'Status',
    'audit.col.module': 'Module',
    'audit.col.duration': 'Duration (s)',
    'audit.col.session': 'Session / IP',
    'audit.empty': 'No audit entries found for the selected filter.',

    // AI Assistant & Voice Chatbot
    'ai.title': 'Gemini Cybersecurity AI Assistant',
    'ai.subtitle': 'Google Gemini engine with voice/text UI commands, anomaly scanning & ISO 27001 RAG',
    'ai.guardrail': 'Zero Trust Guardrail: Executes UI preferences (theme, language, navigation) and advisory analytics — never mutates IAM privileges.',
    'ai.tab.anomalies': 'IAM Anomaly Detector',
    'ai.tab.assistant': 'Gemini Chatbot (Voice & Text)',
    'ai.scan.title': 'Heuristic Access Deviation Analysis',
    'ai.scan.desc': 'Inspects HR lifecycle events and provisioning logs for privilege creep or active accounts remaining after termination.',
    'ai.scan.btn': 'Run Anomaly Scan',
    'ai.scan.running': 'Scanning...',
    'ai.scan.days7': 'Last 7 days',
    'ai.scan.days30': 'Last 30 days',
    'ai.scan.days90': 'Last 90 days',
    'ai.chat.welcome': 'Hello! I am the JML Security AI Assistant powered by Google Gemini. Use your microphone or type commands like "Dark mode", "Light mode", "Switch to Spanish", "Go to Audit", or ask about ISO 27001 and JML playbooks.',
    'ai.chat.placeholder': 'Type or speak: "Light mode", "Switch to Spanish", "Go to Audit"...',
    'ai.chat.send': 'Send',
    'ai.chat.listening': 'Listening to your voice...',
    'ai.chat.thinking': 'Querying Google Gemini and ISO 27001 policies...',
    'ai.chat.mic_start': 'Speak using microphone',
    'ai.chat.mic_stop': 'Stop microphone',
    'ai.chat.mic_unsupported': 'Your browser does not support Web Speech API voice recognition. Use Chrome or Edge.',
    'ai.chat.tts_on': 'Spoken reply enabled',
    'ai.chat.tts_off': 'Spoken reply muted',
    'ai.chat.you': 'YOU',
    'ai.chat.sources': 'Sources',
    'ai.chat.actions_executed': 'Executed actions',
    'ai.widget.title': 'Gemini Voice Assistant',
    'ai.widget.subtitle': 'Voice/text UI control + ISO 27001',
    'ai.widget.quick_dark': 'Dark mode',
    'ai.widget.quick_light': 'Light mode',
    'ai.widget.quick_en': 'Switch to English',
    'ai.widget.quick_es': 'Switch to Spanish',
    'ai.widget.quick_audit': 'Go to Audit',

    // Dashboard Highlights
    'dash.title': 'JML Operations Center & Zero Trust Posture',
    'dash.subtitle': 'Real-time monitoring of Joiner–Mover–Leaver lifecycle and ISO/IEC 27001:2022 compliance',
    'dash.kpi.employees': 'Active Employees',
    'dash.kpi.pending_events': 'Pending JML Events',
    'dash.kpi.orphan': 'Orphan Accounts',
    'dash.kpi.compliance': 'PoLP Compliance',
  }
};

interface LanguageContextType {
  language: Language;
  setLanguage: (nextLang: Language, source?: LangChangeSource) => void;
  toggleLanguage: (source?: LangChangeSource) => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [language, setLanguageState] = useState<Language>(() => {
    const saved = localStorage.getItem('jml_language');
    return saved === 'en' || saved === 'es' ? saved : 'es';
  });

  useEffect(() => {
    document.documentElement.lang = language;
    localStorage.setItem('jml_language', language);
  }, [language]);

  const setLanguage = useCallback((nextLang: Language, source: LangChangeSource = 'manual') => {
    setLanguageState((prev) => {
      if (prev !== nextLang) {
        ApiService.logUIEvent('LANGUAGE_CHANGE', 'UI_LANGUAGE', {
          from: prev,
          to: nextLang,
          source
        });
      }
      return nextLang;
    });
  }, []);

  const toggleLanguage = useCallback(
    (source: LangChangeSource = 'manual') => {
      setLanguage(language === 'es' ? 'en' : 'es', source);
    },
    [language, setLanguage]
  );

  const t = useCallback(
    (key: string): string => {
      return translations[language][key] || translations.es[key] || key;
    },
    [language]
  );

  return (
    <LanguageContext.Provider value={{ language, setLanguage, toggleLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => {
  const ctx = useContext(LanguageContext);
  if (!ctx) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return ctx;
};

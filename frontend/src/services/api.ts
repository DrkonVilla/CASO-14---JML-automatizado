const ENV_API_BASE = (import.meta as any).env?.VITE_API_BASE_URL || '';
const API_BASE = ENV_API_BASE
  ? `${String(ENV_API_BASE).replace(/\/$/, '')}/api/v1`
  : '/api/v1';

export class ApiError extends Error {
  status: number;
  data?: any;

  constructor(status: number, message: string, data?: any) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}

export class ApiService {
  private static getHeaders(): HeadersInit {
    const token = localStorage.getItem('jml_token');
    const sessionId = localStorage.getItem('jml_session_id') || 'sess_default';
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      'x-session-id': sessionId,
      'x-correlation-id': `UI-${Date.now().toString(36).toUpperCase()}`
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    return headers;
  }

  public static async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
      ...this.getHeaders(),
      ...(options.headers as Record<string, string> || {})
    };

    const response = await fetch(url, { ...options, headers });
    if (!response.ok) {
      let errorMsg = `Error ${response.status}: ${response.statusText}`;
      let errorData: any = null;

      try {
        errorData = await response.json();
        if (errorData) {
          if (typeof errorData.detail === 'string') {
            errorMsg = errorData.detail;
          } else if (Array.isArray(errorData.detail)) {
            // Manejo de errores 422 de FastAPI (array de objetos loc, msg, type)
            errorMsg = errorData.detail
              .map((err: any) => {
                const field = Array.isArray(err.loc) ? err.loc[err.loc.length - 1] : '';
                const msg = err.msg || 'Dato inválido';
                return field && field !== 'body' ? `Campo '${field}': ${msg}` : msg;
              })
              .join(' | ');
          } else if (typeof errorData.message === 'string') {
            errorMsg = errorData.message;
          } else if (typeof errorData.detail === 'object' && errorData.detail !== null) {
            errorMsg = JSON.stringify(errorData.detail);
          }
        }
      } catch {
        // En caso de que la respuesta sea HTML o texto plano no JSON
      }

      // Mensajes amigables y legibles si el mensaje resultante es genérico
      if (response.status === 400 && (!errorData || errorMsg.includes(response.statusText))) {
        errorMsg = 'Solicitud incorrecta: verifique los datos del formulario.';
      } else if (response.status === 401) {
        errorMsg = errorData?.detail || 'Sesión no autorizada o expirada. Por favor inicie sesión nuevamente.';
      } else if (response.status === 403) {
        errorMsg = errorData?.detail || 'Acceso denegado: no cuenta con privilegios suficientes para esta acción.';
      } else if (response.status === 409) {
        errorMsg = errorData?.detail || 'Conflicto: ya existe un registro con los datos suministrados.';
      } else if (response.status === 422 && (!errorData || errorMsg.includes(response.statusText))) {
        errorMsg = 'Error de validación: los campos suministrados no cumplen con el formato requerido.';
      } else if (response.status === 500 && (!errorData || errorMsg.includes(response.statusText))) {
        errorMsg = 'Error interno en el servidor (500). Por favor intente más tarde o consulte con el Administrador.';
      }

      throw new ApiError(response.status, errorMsg, errorData);
    }
    return response.json();
  }

  // --- Auth ---
  static async login(username: string, password: string) {
    return this.request<any>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    });
  }

  static async getMe() {
    return this.request<any>('/auth/me');
  }

  static async logout() {
    try {
      await this.request('/auth/logout', { method: 'POST' });
    } finally {
      localStorage.removeItem('jml_token');
      localStorage.removeItem('jml_session_id');
      localStorage.removeItem('jml_user');
    }
  }

  // --- Dashboard ---
  static async getDashboardStats() {
    return this.request<any>('/dashboard/stats');
  }

  // --- Employees ---
  static async getEmployees(search?: string, departmentId?: string, status?: string) {
    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (departmentId) params.append('department_id', departmentId);
    if (status) params.append('status_filter', status);
    return this.request<any[]>(`/employees/?${params.toString()}`);
  }

  static async createEmployee(data: any) {
    return this.request<any>('/employees/', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  static async getDepartments() {
    return this.request<any[]>('/employees/meta/departments');
  }

  static async getPositions() {
    return this.request<any[]>('/employees/meta/positions');
  }

  static async importEmployeesCSV(formData: FormData) {
    const token = localStorage.getItem('jml_token');
    const sessionId = localStorage.getItem('jml_session_id') || 'sess_default';
    const response = await fetch(`${API_BASE}/employees/import-csv`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'x-session-id': sessionId
      },
      body: formData
    });
    if (!response.ok) throw new Error('Error al importar archivo CSV');
    return response.json();
  }

  // --- HR Events (JML) ---
  static async getHREvents(eventType?: string, status?: string) {
    const params = new URLSearchParams();
    if (eventType) params.append('event_type', eventType);
    if (status) params.append('status_filter', status);
    return this.request<any[]>(`/hr-events/?${params.toString()}`);
  }

  static async createHREvent(data: any) {
    return this.request<any>('/hr-events/', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  static async executeHREvent(eventId: string, direct: boolean = true) {
    const query = direct ? '?direct=true' : '';
    return this.request<any>(`/hr-events/${eventId}/execute${query}`, {
      method: 'POST'
    });
  }

  // --- Provisioning & Systems ---
  static async getConnectedSystems() {
    return this.request<any[]>('/provisioning/connected-systems');
  }

  static async getAccounts(isOrphan?: boolean) {
    const params = new URLSearchParams();
    if (isOrphan) params.append('is_orphan', 'true');
    return this.request<any[]>(`/provisioning/accounts?${params.toString()}`);
  }

  static async getExecutions() {
    return this.request<any[]>('/provisioning/executions');
  }

  static async retryExecution(id: string) {
    return this.request<any>(`/provisioning/executions/${id}/retry`, {
      method: 'POST'
    });
  }

  static async runReconciliation() {
    return this.request<any>('/provisioning/reconcile', {
      method: 'POST'
    });
  }

  // --- Approvals ---
  static async getApprovals(status?: string) {
    const params = new URLSearchParams();
    if (status) params.append('status_filter', status);
    return this.request<any[]>(`/approvals/?${params.toString()}`);
  }

  static async decideApproval(id: string, decision: 'APPROVED' | 'REJECTED', reason: string) {
    return this.request<any>(`/approvals/${id}/decision`, {
      method: 'POST',
      body: JSON.stringify({ decision, reason })
    });
  }

  // --- Audit & Navigation ---
  static async getAuditLogs(action?: string, resource?: string) {
    const params = new URLSearchParams();
    if (action) params.append('action', action);
    if (resource) params.append('resource', resource);
    return this.request<any[]>(`/audit/logs?${params.toString()}`);
  }

  static async trackNavigation(moduleName: string, action: 'ENTER' | 'EXIT', durationSeconds: number = 0) {
    try {
      return await this.request('/audit/navigation', {
        method: 'POST',
        body: JSON.stringify({
          module_name: moduleName,
          action,
          duration_seconds: durationSeconds
        })
      });
    } catch {
      // Telemetry failures should not block user experience
    }
  }

  static async getModuleAccessHistory() {
    return this.request<any[]>('/audit/module-access');
  }

  static async logUIEvent(action: string, resource: string = 'UI_PREFERENCE', details: Record<string, any> = {}) {
    if (!localStorage.getItem('jml_token')) return;
    try {
      return await this.request('/audit/ui-event', {
        method: 'POST',
        body: JSON.stringify({
          action,
          resource,
          status: 'SUCCESS',
          details
        })
      });
    } catch {
      // Telemetry failures should not block user experience
    }
  }

  // --- Incidents ---
  static async getIncidents(severity?: string, status?: string) {
    const params = new URLSearchParams();
    if (severity) params.append('severity', severity);
    if (status) params.append('status_filter', status);
    return this.request<any[]>(`/incidents/?${params.toString()}`);
  }

  static async updateIncident(id: string, data: any) {
    return this.request<any>(`/incidents/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  // --- Reports ---
  static async generateReport(reportType: string, fileFormat: string, title?: string) {
    return this.request<any>('/reports/generate', {
      method: 'POST',
      body: JSON.stringify({
        report_type: reportType,
        file_format: fileFormat,
        title
      })
    });
  }

  static async getReportHistory() {
    return this.request<any[]>('/reports/history');
  }

  static async downloadReport(reportId: string, filename: string) {
    const token = localStorage.getItem('jml_token');
    const queryParam = token ? `?token=${encodeURIComponent(token)}` : '';
    const response = await fetch(`${API_BASE}/reports/download/${reportId}${queryParam}`, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    });
    if (!response.ok) {
      let msg = `Error ${response.status}`;
      try {
        const errJson = await response.json();
        msg = errJson.detail || msg;
      } catch {
        // ignore
      }
      throw new Error(msg);
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    // Do NOT revoke immediately: Chrome/Edge need time to read the stream into disk
    setTimeout(() => {
      window.URL.revokeObjectURL(url);
      if (document.body.contains(a)) {
        document.body.removeChild(a);
      }
    }, 10000);
  }

  // --- AI Assistant (Google Gemini + Voice/UI Commands) ---
  static async getAIStatus() {
    return this.request<any>('/ai/status');
  }

  static async detectAnomalies(windowDays: number = 30) {
    return this.request<any>('/ai/anomalies', {
      method: 'POST',
      body: JSON.stringify({ window_days: windowDays })
    });
  }

  static async queryAIAssistant(
    query: string,
    contextType: string = 'GENERAL',
    language: 'es' | 'en' = 'es',
    inputMode: 'text' | 'voice' = 'text',
    currentTheme: 'dark' | 'light' = 'dark'
  ) {
    return this.request<any>('/ai/assistant-query', {
      method: 'POST',
      body: JSON.stringify({
        query,
        context_type: contextType,
        language,
        input_mode: inputMode,
        current_theme: currentTheme
      })
    });
  }

  static async sendVoiceCommand(
    audioBase64: string,
    mimeType: string = 'audio/webm',
    language: 'es' | 'en' = 'es',
    currentTheme: 'dark' | 'light' = 'dark',
    fallbackTranscript?: string
  ) {
    return this.request<any>('/ai/voice-command', {
      method: 'POST',
      body: JSON.stringify({
        audio_base64: audioBase64,
        mime_type: mimeType,
        language,
        current_theme: currentTheme,
        fallback_transcript: fallbackTranscript || null
      })
    });
  }

  // --- Integrations ---
  static async getIntegrationsStatus() {
    return this.request<any[]>('/integrations/status');
  }

  static async testIntegrationConnection(systemId: string) {
    return this.request<any>(`/integrations/test-connection/${systemId}`, {
      method: 'POST'
    });
  }
}

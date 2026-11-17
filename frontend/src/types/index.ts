export interface User {
  id: string;
  username: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_superuser: boolean;
  department?: string;
  created_at: string;
  roles: Role[];
  permissions?: string[];
}

export interface Permission {
  id?: string;
  code: string;
  module?: string;
  action?: string;
  description?: string;
}

export interface Role {
  id: string;
  name: string;
  description?: string;
  is_system_role: boolean;
  permissions?: Permission[];
}

export interface AuthState {
  user: User | null;
  token: string | null;
  sessionId: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}

export interface Department {
  id: string;
  code: string;
  name: string;
  description?: string;
}

export interface Position {
  id: string;
  code: string;
  title: string;
  department_id?: string;
}

export interface Employee {
  id: string;
  employee_number: string;
  first_name: string;
  last_name: string;
  email: string;
  personal_email?: string;
  phone?: string;
  national_id: string;
  status: 'ACTIVE' | 'PENDING_JOIN' | 'MOVED' | 'TERMINATED';
  hire_date: string;
  termination_date?: string;
  department_id?: string;
  position_id?: string;
  department?: Department;
  position?: Position;
  location: string;
  created_at: string;
}

export interface HREvent {
  id: string;
  event_type: 'JOINER' | 'MOVER' | 'LEAVER';
  employee_id: string;
  effective_date: string;
  status: 'PENDING' | 'IN_PROGRESS' | 'COMPLETED' | 'FAILED';
  idempotency_key: string;
  correlation_id: string;
  source: string;
  payload?: any;
  result_summary?: string;
  created_at: string;
  employee?: Employee;
}

export interface ConnectedSystem {
  id: string;
  name: string;
  system_type: string;
  is_active: boolean;
  is_simulated: boolean;
  health: 'OPERATIONAL' | 'DEGRADED' | 'DISABLED';
  mode: string;
  last_sync?: string;
}

export interface Account {
  id: string;
  employee_id?: string;
  system_id: string;
  account_identifier: string;
  status: 'ACTIVE' | 'SUSPENDED' | 'ORPHAN';
  is_privileged: boolean;
  system?: ConnectedSystem;
  created_at: string;
}

export interface WorkflowExecution {
  id: string;
  hr_event_id?: string;
  correlation_id: string;
  execution_engine: string;
  n8n_execution_id?: string;
  status: 'SUCCESS' | 'FAILED' | 'RUNNING' | 'RETRYING';
  started_at: string;
  completed_at?: string;
  duration_seconds?: number;
  retry_count: number;
  error_message?: string;
  steps: WorkflowStep[];
}

export interface WorkflowStep {
  id: string;
  step_number: number;
  step_name: string;
  target_system?: string;
  status: 'SUCCESS' | 'FAILED' | 'SKIPPED' | 'WARNING';
  input_payload?: any;
  output_payload?: any;
  error_details?: string;
  executed_at: string;
}

export interface ApprovalRequest {
  id: string;
  hr_event_id?: string;
  request_type: string;
  title: string;
  justification: string;
  requester_id?: string;
  approver_id?: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED';
  decision_reason?: string;
  requested_at: string;
  decided_at?: string;
  valid_until?: string;
}

export interface SecurityIncident {
  id: string;
  incident_number: string;
  title: string;
  description: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  status: 'OPEN' | 'IN_TRIAGE' | 'RESOLVED' | 'CLOSED';
  affected_system?: string;
  correlation_id?: string;
  created_at: string;
  resolved_at?: string;
}

export interface AuditLog {
  id: string;
  username?: string;
  role_name?: string;
  action: string;
  resource: string;
  resource_id?: string;
  status: string;
  ip_address?: string;
  session_id?: string;
  correlation_id?: string;
  details?: any;
  timestamp: string;
}

export interface ModuleAccessLog {
  id: string;
  module_name: string;
  action: 'ENTER' | 'EXIT';
  timestamp: string;
  duration_seconds: number;
  ip_address?: string;
}

export interface DashboardKPIs {
  total_employees: number;
  active_employees: number;
  pending_joiners: number;
  terminated_employees: number;
  total_accounts: number;
  active_accounts: number;
  suspended_accounts: number;
  joiners_processed: number;
  movers_processed: number;
  leavers_processed: number;
  pending_approvals: number;
  active_incidents: number;
  critical_incidents: number;
  successful_executions: number;
  failed_executions: number;
  avg_provisioning_seconds: number;
  orphan_accounts: number;
  zombie_accounts: number;
  residual_access_detected: number;
  hours_saved_hypothesis: number;
  sla_compliance_rate: number;
}


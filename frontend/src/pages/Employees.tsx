import React, { useState, useEffect } from 'react';
import {
  Search,
  UserPlus,
  Upload,
  FileSpreadsheet,
  AlertCircle,
  CheckCircle2,
  X,
  Mail,
  Loader2
} from 'lucide-react';
import { ApiService, ApiError } from '../services/api';
import { Employee, Department, Position } from '../types';
import { useAuth } from '../contexts/AuthContext';
import { useLanguage } from '../contexts/LanguageContext';

export const Employees: React.FC = () => {
  const { hasPermission } = useAuth();
  const { language } = useLanguage();
  const isEn = language === 'en';
  const canWrite = hasPermission('employees:write');
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [positions, setPositions] = useState<Position[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [importStatus, setImportStatus] = useState<string | null>(null);

  const [formError, setFormError] = useState<string | null>(null);
  const [formSuccess, setFormSuccess] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const initialFormData = {
    employee_number: '',
    first_name: '',
    last_name: '',
    email: '',
    national_id: '',
    phone: '',
    department_id: '',
    position_id: '',
    location: 'Sede Central',
    status: 'ACTIVE',
    hire_date: new Date().toISOString().split('T')[0]
  };

  const [formData, setFormData] = useState(initialFormData);

  const loadEmployees = async () => {
    try {
      setLoading(true);
      const res = await ApiService.getEmployees(search);
      setEmployees(res);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadMetadata = async () => {
    try {
      const [depts, pos] = await Promise.all([
        ApiService.getDepartments().catch(() => []),
        ApiService.getPositions().catch(() => [])
      ]);
      setDepartments(depts);
      setPositions(pos);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadEmployees();
    loadMetadata();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search]);

  const openAddModal = () => {
    setFormError(null);
    setFormData(initialFormData);
    setShowAddModal(true);
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    setIsSubmitting(true);

    try {
      const payload: any = {
        employee_number: formData.employee_number.trim(),
        first_name: formData.first_name.trim(),
        last_name: formData.last_name.trim(),
        email: formData.email.trim().toLowerCase(),
        national_id: formData.national_id.trim(),
        status: formData.status,
        hire_date: formData.hire_date,
        location: formData.location || 'Sede Central'
      };

      if (formData.phone && formData.phone.trim()) payload.phone = formData.phone.trim();
      if (formData.department_id) payload.department_id = formData.department_id;
      if (formData.position_id) payload.position_id = formData.position_id;

      const newEmp = await ApiService.createEmployee(payload);

      setFormSuccess(
        isEn
          ? `Employee ${newEmp.first_name} ${newEmp.last_name} (${newEmp.employee_number}) registered and activated successfully.`
          : `Colaborador ${newEmp.first_name} ${newEmp.last_name} (${newEmp.employee_number}) registrado y activado con éxito.`
      );
      setShowAddModal(false);
      setFormData(initialFormData);
      await loadEmployees();

      setTimeout(() => setFormSuccess(null), 5000);
    } catch (err: any) {
      let readableMessage = isEn
        ? 'Unexpected error registering employee.'
        : 'Error inesperado al registrar el colaborador.';

      if (err instanceof ApiError) {
        readableMessage = `Error ${err.status}: ${err.message}`;
      } else if (err.message) {
        readableMessage = err.message;
      }
      setFormError(readableMessage);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleCSVUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const data = new FormData();
    data.append('file', file);
    setImportStatus(isEn ? 'Processing CSV file...' : 'Procesando archivo CSV...');

    try {
      const res = await ApiService.importEmployeesCSV(data);
      setImportStatus(
        isEn
          ? `Success! Imported ${res.imported_count} employees.`
          : `¡Éxito! Se importaron ${res.imported_count} colaboradores.`
      );
      setTimeout(() => {
        setShowImportModal(false);
        setImportStatus(null);
        loadEmployees();
      }, 1500);
    } catch (err: any) {
      setImportStatus(`Error: ${err.message}`);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header & Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            {isEn ? 'Organization Employees' : 'Colaboradores de la Organización'}
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            {isEn
              ? 'HR identity directory linked to IT lifecycle provisioning (Joiner–Mover–Leaver)'
              : 'Registro de identidades de Recursos Humanos vinculadas al aprovisionamiento TI (Joiner–Mover–Leaver)'}
          </p>
        </div>

        {canWrite ? (
          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowImportModal(true)}
              className="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-lg border border-slate-700 transition flex items-center gap-2"
            >
              <Upload className="w-3.5 h-3.5 text-cyan-400" />
              <span>{isEn ? 'Import CSV' : 'Importar CSV'}</span>
            </button>
            <button
              onClick={openAddModal}
              className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow-lg shadow-cyan-600/20 transition flex items-center gap-2 cursor-pointer"
            >
              <UserPlus className="w-3.5 h-3.5" />
              <span>{isEn ? 'New Employee' : 'Nuevo Colaborador'}</span>
            </button>
          </div>
        ) : (
          <div className="px-3 py-1.5 bg-slate-800/60 border border-slate-700/60 rounded-lg text-slate-400 text-xs flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-slate-500" />
            <span>{isEn ? 'Read-Only Mode' : 'Modo Consulta (Solo Lectura)'}</span>
          </div>
        )}
      </div>

      {/* Global Success Notification */}
      {formSuccess && (
        <div className="p-4 bg-emerald-500/10 border border-emerald-500/30 rounded-xl flex items-center justify-between text-xs text-emerald-300">
          <div className="flex items-center gap-2.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
            <span className="font-medium">{formSuccess}</span>
          </div>
          <button onClick={() => setFormSuccess(null)} className="text-emerald-400 hover:text-emerald-200">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Search Bar */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex items-center gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={
              isEn
                ? 'Search by name, email, or employee number...'
                : 'Buscar por nombre, correo o número de colaborador...'
            }
            className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500 transition"
          />
        </div>
      </div>

      {/* Employees Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Employee' : 'Colaborador'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Employee ID' : 'Identificador'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'National ID' : 'DNI / Documento'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Department' : 'Departamento'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Position' : 'Cargo'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Hire Date' : 'Fecha Ingreso'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'HR Status' : 'Estado RR. HH.'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {employees.map((emp) => (
                <tr key={emp.id} className="hover:bg-slate-800/40 transition">
                  <td className="px-5 py-3.5">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center font-bold text-xs text-cyan-400">
                        {emp.first_name ? emp.first_name[0] : ''}{emp.last_name ? emp.last_name[0] : ''}
                      </div>
                      <div>
                        <span className="font-semibold text-slate-100 block">{emp.first_name} {emp.last_name}</span>
                        <span className="text-[11px] text-slate-400 flex items-center gap-1">
                          <Mail className="w-3 h-3 text-slate-500" />
                          <span>{emp.email}</span>
                        </span>
                      </div>
                    </div>
                  </td>
                  <td className="px-5 py-3.5 font-mono text-[11px] text-cyan-300">{emp.employee_number}</td>
                  <td className="px-5 py-3.5 font-mono text-[11px] text-slate-400">{emp.national_id || '—'}</td>
                  <td className="px-5 py-3.5">
                    <span className="text-slate-300 font-medium">{emp.department?.name || 'General'}</span>
                  </td>
                  <td className="px-5 py-3.5">
                    <span className="text-slate-300">{emp.position?.title || (isEn ? 'Specialist' : 'Especialista')}</span>
                  </td>
                  <td className="px-5 py-3.5 text-slate-400">{emp.hire_date}</td>
                  <td className="px-5 py-3.5">
                    <span
                      className={`px-2.5 py-1 text-[10px] font-bold rounded-full inline-block border ${
                        emp.status === 'ACTIVE'
                          ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                          : emp.status === 'PENDING_JOIN'
                          ? 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                          : 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                      }`}
                    >
                      {emp.status}
                    </span>
                  </td>
                </tr>
              ))}
              {employees.length === 0 && !loading && (
                <tr>
                  <td colSpan={7} className="px-5 py-8 text-center text-slate-500">
                    {isEn ? 'No registered employees found.' : 'No se encontraron colaboradores registrados.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Employee Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <UserPlus className="w-5 h-5 text-cyan-400" />
                <h3 className="text-base font-semibold text-white">
                  {isEn ? 'New HR Employee' : 'Nuevo Colaborador RR. HH.'}
                </h3>
              </div>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-white transition">
                <X className="w-5 h-5" />
              </button>
            </div>

            {formError && (
              <div className="mt-4 p-3.5 bg-rose-500/10 border border-rose-500/30 rounded-xl flex items-start gap-2.5 text-xs text-rose-300">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                <div className="flex-1">
                  <p className="font-semibold text-rose-200">
                    {isEn ? 'Could not register employee' : 'No se pudo registrar el colaborador'}
                  </p>
                  <p className="mt-1 leading-relaxed text-[11px]">{formError}</p>
                </div>
                <button type="button" onClick={() => setFormError(null)} className="text-rose-400 hover:text-rose-200">
                  <X className="w-4 h-4" />
                </button>
              </div>
            )}

            <form onSubmit={handleCreate} className="space-y-4 mt-4 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">
                    {isEn ? 'First Name' : 'Nombres'} <span className="text-cyan-400">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.first_name}
                    onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition"
                    placeholder="Carlos"
                  />
                </div>
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">
                    {isEn ? 'Last Name' : 'Apellidos'} <span className="text-cyan-400">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.last_name}
                    onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition"
                    placeholder="Mendoza"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">
                    {isEn ? 'Corporate Email' : 'Correo Corporativo'} <span className="text-cyan-400">*</span>
                  </label>
                  <input
                    type="email"
                    required
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition"
                    placeholder="carlos.mendoza@example.test"
                  />
                </div>
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">
                    {isEn ? 'Employee Number' : 'Número de Empleado'} <span className="text-cyan-400">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.employee_number}
                    onChange={(e) => setFormData({ ...formData, employee_number: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition font-mono"
                    placeholder="EMP-001"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">
                    {isEn ? 'National ID' : 'Documento Nacional / DNI'} <span className="text-cyan-400">*</span>
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.national_id}
                    onChange={(e) => setFormData({ ...formData, national_id: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition font-mono"
                    placeholder="73638498"
                  />
                </div>
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">
                    {isEn ? 'Hire Date' : 'Fecha de Ingreso'} <span className="text-cyan-400">*</span>
                  </label>
                  <input
                    type="date"
                    required
                    value={formData.hire_date}
                    onChange={(e) => setFormData({ ...formData, hire_date: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">{isEn ? 'Department' : 'Departamento'}</label>
                  <select
                    value={formData.department_id}
                    onChange={(e) => setFormData({ ...formData, department_id: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition"
                  >
                    <option value="">{isEn ? '-- Unassigned --' : '-- Sin departamento asignado --'}</option>
                    {departments.map((dept) => (
                      <option key={dept.id} value={dept.id}>
                        {dept.name} ({dept.code})
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 mb-1 font-medium">{isEn ? 'Position / Role' : 'Cargo / Posición'}</label>
                  <select
                    value={formData.position_id}
                    onChange={(e) => setFormData({ ...formData, position_id: e.target.value })}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 transition"
                  >
                    <option value="">{isEn ? '-- Unassigned --' : '-- Sin cargo asignado --'}</option>
                    {positions.map((pos) => (
                      <option key={pos.id} value={pos.id}>
                        {pos.title} ({pos.code})
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="pt-4 flex justify-end gap-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  disabled={isSubmitting}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg text-slate-300 font-medium transition cursor-pointer"
                >
                  {isEn ? 'Cancel' : 'Cancelar'}
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="keep-white px-4 py-2 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 rounded-lg text-white font-medium shadow-md shadow-cyan-600/20 transition flex items-center gap-2 cursor-pointer"
                >
                  {isSubmitting && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                  <span>
                    {isSubmitting
                      ? isEn ? 'Saving...' : 'Guardando...'
                      : isEn ? 'Save & Activate' : 'Guardar y Activar'}
                  </span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* CSV Import Modal */}
      {showImportModal && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-base font-semibold text-white">
                {isEn ? 'Import HR CSV Batch' : 'Importar Lote CSV de RR. HH.'}
              </h3>
              <button onClick={() => setShowImportModal(false)} className="text-slate-400 hover:text-white transition">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="mt-5 text-center p-6 border-2 border-dashed border-slate-700 hover:border-cyan-500/60 rounded-xl bg-slate-950/50 transition">
              <FileSpreadsheet className="w-10 h-10 text-cyan-400 mx-auto mb-3" />
              <p className="text-xs text-slate-300 font-medium">
                {isEn ? 'Select payroll or HR CSV file' : 'Seleccione archivo CSV de nómina o selección'}
              </p>
              <p className="text-[11px] text-slate-500 mt-1">
                {isEn ? 'Format' : 'Formato'}: employee_number, first_name, last_name, email, national_id, department
              </p>
              <input
                type="file"
                accept=".csv"
                onChange={handleCSVUpload}
                className="mt-4 text-xs text-slate-400 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-cyan-600 file:text-white hover:file:bg-cyan-500 cursor-pointer"
              />
            </div>

            {importStatus && (
              <p className="mt-4 text-xs font-semibold text-cyan-400 text-center animate-pulse">
                {importStatus}
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

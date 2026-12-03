import React, { useState, useEffect } from 'react';
import { FileText, FileSpreadsheet, Download } from 'lucide-react';
import { ApiService } from '../services/api';
import { useLanguage } from '../contexts/LanguageContext';

export const Reports: React.FC = () => {
  const { language } = useLanguage();
  const isEn = language === 'en';
  const [history, setHistory] = useState<any[]>([]);
  const [generatingType, setGeneratingType] = useState<string | null>(null);
  const [downloadingId, setDownloadingId] = useState<string | null>(null);

  const loadHistory = async () => {
    try {
      const res = await ApiService.getReportHistory();
      setHistory(res);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleGenerate = async (reportType: string, fileFormat: 'PDF' | 'DOCX' | 'XLSX') => {
    try {
      setGeneratingType(`${reportType}-${fileFormat}`);
      const res = await ApiService.generateReport(reportType, fileFormat);
      await loadHistory();
      const ext = fileFormat.toLowerCase();
      const filename = `${reportType.toLowerCase()}_${new Date().toISOString().split('T')[0]}.${ext}`;
      await ApiService.downloadReport(res.id, filename);
    } catch (err: any) {
      alert(isEn ? `Error generating or downloading report: ${err.message}` : `Error al generar o descargar reporte: ${err.message}`);
    } finally {
      setGeneratingType(null);
    }
  };

  const reportTemplates = [
    {
      type: 'JML_EXECUTIVE',
      title: isEn ? 'JML Executive Management Summary' : 'Resumen Ejecutivo de Gestión JML',
      description: isEn
        ? 'Consolidated joiner, mover, and leaver metrics, SLA compliance, and security posture.'
        : 'Métricas consolidadas de altas, cambios y bajas, cumplimiento de SLA y postura de seguridad.'
    },
    {
      type: 'ORPHAN_ACCOUNTS',
      title: isEn ? 'Orphan Accounts & Residual Access Audit' : 'Auditoría de Cuentas Huérfanas y Accesos Residuales',
      description: isEn
        ? 'Detailed ISO 27001 audit evidence on unassigned accounts and excessive residual privileges.'
        : 'Evidencias detalladas para auditores ISO 27001 sobre cuentas sin asignación y privilegios excedentes.'
    },
    {
      type: 'SLA_METRICS',
      title: isEn ? 'SLA Metrics & Operational Savings' : 'Métricas de SLA y Ahorro Operativo',
      description: isEn
        ? 'Mean provisioning/revocation time analysis and operational man-hours saved calculation.'
        : 'Análisis de tiempos medios de aprovisionamiento/revocación y cálculo de horas hombre ahorradas.'
    }
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">
          {isEn ? 'Reports & Audit Evidence Center' : 'Centro de Reportes y Evidencias de Auditoría'}
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          {isEn
            ? 'Export executive compliance reports in PDF, Microsoft Word (.docx), and Microsoft Excel (.xlsx) formats'
            : 'Exportación de informes ejecutivos en formatos PDF, Microsoft Word (.docx) y Microsoft Excel (.xlsx)'}
        </p>
      </div>

      {/* Generation Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {reportTemplates.map((tpl) => (
          <div key={tpl.type} className="bg-slate-900 border border-slate-800 rounded-xl p-6 flex flex-col justify-between shadow-xl">
            <div>
              <div className="w-10 h-10 rounded-xl bg-cyan-500/10 text-cyan-400 flex items-center justify-center mb-4 border border-cyan-500/20">
                <FileText className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-100">{tpl.title}</h3>
              <p className="text-xs text-slate-400 mt-2 leading-relaxed">{tpl.description}</p>
            </div>

            <div className="mt-6 pt-4 border-t border-slate-800">
              <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block mb-2.5">
                {isEn ? 'Generate & Download as:' : 'Generar y Descargar en:'}
              </span>
              <div className="grid grid-cols-3 gap-2">
                <button
                  onClick={() => handleGenerate(tpl.type, 'PDF')}
                  disabled={generatingType === `${tpl.type}-PDF`}
                  className="py-2 bg-slate-800 hover:bg-slate-700 text-rose-400 rounded-lg text-xs font-semibold border border-slate-700 transition flex items-center justify-center gap-1.5"
                >
                  <FileText className="w-3.5 h-3.5" />
                  <span>PDF</span>
                </button>
                <button
                  onClick={() => handleGenerate(tpl.type, 'DOCX')}
                  disabled={generatingType === `${tpl.type}-DOCX`}
                  className="py-2 bg-slate-800 hover:bg-slate-700 text-blue-400 rounded-lg text-xs font-semibold border border-slate-700 transition flex items-center justify-center gap-1.5"
                >
                  <FileText className="w-3.5 h-3.5" />
                  <span>Word</span>
                </button>
                <button
                  onClick={() => handleGenerate(tpl.type, 'XLSX')}
                  disabled={generatingType === `${tpl.type}-XLSX`}
                  className="py-2 bg-slate-800 hover:bg-slate-700 text-emerald-400 rounded-lg text-xs font-semibold border border-slate-700 transition flex items-center justify-center gap-1.5"
                >
                  <FileSpreadsheet className="w-3.5 h-3.5" />
                  <span>Excel</span>
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Generated Reports History Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="p-5 border-b border-slate-800 flex items-center justify-between">
          <h3 className="text-sm font-semibold text-white">
            {isEn ? 'Issued Reports History' : 'Historial de Reportes Emitidos'}
          </h3>
          <span className="text-xs text-slate-400">
            {isEn ? `Total: ${history.length} files` : `Total: ${history.length} archivos`}
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Report Title' : 'Título del Reporte'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Format' : 'Formato'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Generated By' : 'Generado Por'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Size' : 'Tamaño'}</th>
                <th className="px-5 py-3.5 font-semibold">{isEn ? 'Issued Date' : 'Fecha de Emisión'}</th>
                <th className="px-5 py-3.5 font-semibold text-right">{isEn ? 'Download' : 'Descarga'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {history.map((rep) => (
                <tr key={rep.id} className="hover:bg-slate-800/40 transition">
                  <td className="px-5 py-3.5 font-semibold text-slate-100">{rep.report_title}</td>
                  <td className="px-5 py-3.5">
                    <span
                      className={`px-2 py-0.5 text-[10px] font-bold rounded border ${
                        rep.file_format === 'PDF'
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                          : rep.file_format === 'DOCX'
                          ? 'bg-blue-500/10 text-blue-400 border-blue-500/20'
                          : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                      }`}
                    >
                      {rep.file_format}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-slate-300">{rep.generated_by}</td>
                  <td className="px-5 py-3.5 font-mono text-slate-400">
                    {Math.round(rep.file_size_bytes / 1024)} KB
                  </td>
                  <td className="px-5 py-3.5 text-slate-400 font-mono">
                    {new Date(rep.created_at).toLocaleString()}
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    <button
                      onClick={async () => {
                        try {
                          setDownloadingId(rep.id);
                          const ext = (rep.file_format || 'pdf').toLowerCase();
                          const cleanTitle = rep.report_title.replace(/[^\w\s-]/gi, '').replace(/\s+/g, '_');
                          const filename = `${cleanTitle}.${ext}`;
                          await ApiService.downloadReport(rep.id, filename);
                        } catch (err: any) {
                          alert(isEn ? `Download error: ${err.message}` : `Error al descargar: ${err.message}`);
                        } finally {
                          setDownloadingId(null);
                        }
                      }}
                      disabled={downloadingId === rep.id}
                      className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-cyan-400 border border-slate-700 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 transition ml-auto"
                    >
                      <Download className={`w-3.5 h-3.5 ${downloadingId === rep.id ? 'animate-bounce' : ''}`} />
                      <span>
                        {downloadingId === rep.id
                          ? isEn ? 'Downloading...' : 'Descargando...'
                          : isEn ? 'Download' : 'Descargar'}
                      </span>
                    </button>
                  </td>
                </tr>
              ))}
              {history.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-5 py-8 text-center text-slate-500">
                    {isEn ? 'No reports have been generated in this session.' : 'No se han generado reportes en esta sesión.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

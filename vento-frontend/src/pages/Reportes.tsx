import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  BrainCircuit,
  Calendar,
  Download,
  FileSpreadsheet,
  FileText,
  Package,
  ShieldCheck,
  TrendingUp,
} from 'lucide-react';
import { isAxiosError } from 'axios';
import { api } from '../lib/axios';
import { useUIStore } from '../store/uiStore';

interface ProductoOption {
  id_producto: number;
  sku: string;
  nombre: string;
}

export default function Reportes() {
  const { addToast } = useUIStore();
  const [busyKey, setBusyKey] = useState<string | null>(null);
  const [fechaDesde, setFechaDesde] = useState('');
  const [fechaHasta, setFechaHasta] = useState('');
  const [productoSarima, setProductoSarima] = useState('');
  const [diasSarima, setDiasSarima] = useState(14);

  const { data: productos = [] } = useQuery<ProductoOption[]>({
    queryKey: ['reportes-productos-sarima'],
    queryFn: async () => (await api.get('/predicciones/productos')).data,
  });

  const aplicarRangoRapido = (dias: number | null) => {
    if (dias === null) {
      setFechaDesde('');
      setFechaHasta('');
      return;
    }
    const hoy = new Date();
    const ini = new Date(hoy);
    ini.setDate(hoy.getDate() - dias);
    const iso = (d: Date) =>
      `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    setFechaDesde(iso(ini));
    setFechaHasta(iso(hoy));
  };

  const downloadReport = async (
    key: string,
    url: string,
    filename: string,
    params?: Record<string, string | number | undefined>,
  ) => {
    setBusyKey(key);
    try {
      const cleanParams = params
        ? Object.fromEntries(Object.entries(params).filter(([, v]) => v !== '' && v !== undefined))
        : undefined;
      const response = await api.get(url, { responseType: 'blob', params: cleanParams });
      const blob = new Blob([response.data]);
      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.setAttribute('download', filename);
      document.body.appendChild(link);
      link.click();
      link.parentNode?.removeChild(link);
      window.URL.revokeObjectURL(downloadUrl);
      addToast(`Reporte descargado: ${filename}`, 'success');
    } catch (error: unknown) {
      if (isAxiosError(error) && error.response?.status === 403) {
        addToast('No tienes permiso para descargar este reporte.', 'error');
      } else {
        addToast('Error al generar el reporte. Verifica los parámetros e intenta de nuevo.', 'error');
      }
    } finally {
      setBusyKey(null);
    }
  };

  const ventasParams = { fecha_desde: fechaDesde || undefined, fecha_hasta: fechaHasta || undefined };
  const sarimaParams = {
    producto_id: productoSarima ? Number(productoSarima) : undefined,
    dias_proyeccion: diasSarima,
    nivel_servicio: 0.95,
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      {/* Cabecera ejecutiva */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-2xl font-black tracking-tight text-slate-900">
              Centro Ejecutivo de Reportes, Auditoría e IA
            </h2>
            <p className="mt-1 max-w-3xl text-sm text-slate-500">
              Documentos PDF vectoriales y libros Excel multi-hoja con diseño de impresión A4 horizontal, tablas dinámicas de resumen y gráficos nativos.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-xs font-bold">
            <span className="rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-blue-700">PDF Vectorial + Gráficos</span>
            <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-emerald-700">Excel Multi-hoja + Charts</span>
            <span className="rounded-full border border-purple-200 bg-purple-50 px-3 py-1 text-purple-700">Motor IA SARIMA</span>
          </div>
        </div>

        {/* Barra de filtros para Ventas */}
        <div className="mt-5 flex flex-wrap items-end gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-600">
            <Calendar size={15} className="text-blue-600" /> Período (Ventas):
          </div>
          <label className="text-xs font-semibold text-slate-500">
            Desde
            <input
              type="date"
              value={fechaDesde}
              onChange={(e) => setFechaDesde(e.target.value)}
              className="ml-2 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-800"
            />
          </label>
          <label className="text-xs font-semibold text-slate-500">
            Hasta
            <input
              type="date"
              value={fechaHasta}
              min={fechaDesde || undefined}
              onChange={(e) => setFechaHasta(e.target.value)}
              className="ml-2 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-800"
            />
          </label>
          <div className="flex flex-wrap gap-1.5">
            {[
              { label: '7 días', val: 7 },
              { label: '14 días', val: 14 },
              { label: '30 días', val: 30 },
              { label: 'Todo', val: null },
            ].map((btn) => (
              <button
                key={btn.label}
                type="button"
                onClick={() => aplicarRangoRapido(btn.val)}
                className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-bold text-slate-600 hover:border-blue-300 hover:text-blue-700"
              >
                {btn.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Grilla de Reportes */}
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
        {/* 1. Reporte de Ventas Realizadas */}
        <div className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
          <div className="flex-1 p-6">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-blue-100 bg-blue-50">
                <TrendingUp className="text-blue-600" size={24} />
              </div>
              <span className="rounded-full bg-blue-50 px-2.5 py-1 text-[11px] font-bold text-blue-700">Comercial</span>
            </div>
            <h3 className="mb-2 text-lg font-bold text-slate-800">Ventas Realizadas y Rentabilidad</h3>
            <p className="text-sm text-slate-600">
              KPIs de ingresos, utilidad bruta, margen, tendencia diaria, participación por método de pago, desempeño por sucursal y Top 10 productos.
            </p>
          </div>
          <div className="grid grid-cols-2 gap-2 border-t border-slate-100 bg-slate-50 px-5 py-4">
            <button
              onClick={() => downloadReport('vta-pdf', '/reportes/ventas/pdf', 'reporte_ventas.pdf', ventasParams)}
              disabled={busyKey !== null}
              className="flex items-center justify-center gap-1.5 rounded-lg bg-red-600 px-3 py-2 text-xs font-bold text-white transition-colors hover:bg-red-700 disabled:opacity-50"
            >
              <FileText size={15} />
              {busyKey === 'vta-pdf' ? 'Generando…' : 'PDF'}
            </button>
            <button
              onClick={() => downloadReport('vta-xls', '/reportes/ventas/excel', 'reporte_ventas.xlsx', ventasParams)}
              disabled={busyKey !== null}
              className="flex items-center justify-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-2 text-xs font-bold text-white transition-colors hover:bg-emerald-700 disabled:opacity-50"
            >
              <FileSpreadsheet size={15} />
              {busyKey === 'vta-xls' ? 'Generando…' : 'Excel'}
            </button>
          </div>
        </div>

        {/* 2. Reporte IA SARIMA & Plan ROP */}
        <div className="flex flex-col overflow-hidden rounded-2xl border border-purple-200 bg-white shadow-xs">
          <div className="flex-1 p-6">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-purple-100 bg-purple-50">
                <BrainCircuit className="text-purple-600" size={24} />
              </div>
              <span className="rounded-full bg-purple-50 px-2.5 py-1 text-[11px] font-bold text-purple-700">IA · SARIMA</span>
            </div>
            <h3 className="mb-2 text-lg font-bold text-slate-800">Reporte Predictivo IA (SARIMA)</h3>
            <p className="mb-3 text-sm text-slate-600">
              Curva histórica vs pronóstico estacional SARIMA con banda de confianza 95%, comparativo Stock vs ROP y plan global de reposición.
            </p>
            <div className="space-y-2">
              <select
                aria-label="Producto para pronóstico SARIMA"
                value={productoSarima}
                onChange={(e) => setProductoSarima(e.target.value)}
                className="w-full rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-semibold text-slate-700"
              >
                <option value="">Producto líder en ventas (automático)</option>
                {productos.slice(0, 30).map((p) => (
                  <option key={p.id_producto} value={p.id_producto}>
                    {p.sku} — {p.nombre}
                  </option>
                ))}
              </select>
              <div className="flex gap-1.5">
                {[7, 14, 30].map((d) => (
                  <button
                    key={d}
                    type="button"
                    onClick={() => setDiasSarima(d)}
                    className={`flex-1 rounded-lg border py-1 text-xs font-bold ${
                      diasSarima === d
                        ? 'border-purple-600 bg-purple-600 text-white'
                        : 'border-slate-200 bg-slate-50 text-slate-600'
                    }`}
                  >
                    {d} días
                  </button>
                ))}
              </div>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2 border-t border-slate-100 bg-slate-50 px-5 py-4">
            <button
              onClick={() => downloadReport('sar-pdf', '/reportes/sarima/pdf', 'reporte_sarima_ia.pdf', sarimaParams)}
              disabled={busyKey !== null}
              className="flex items-center justify-center gap-1.5 rounded-lg bg-purple-600 px-3 py-2 text-xs font-bold text-white transition-colors hover:bg-purple-700 disabled:opacity-50"
            >
              <FileText size={15} />
              {busyKey === 'sar-pdf' ? 'Calculando…' : 'PDF IA'}
            </button>
            <button
              onClick={() => downloadReport('sar-xls', '/reportes/sarima/excel', 'reporte_sarima_ia.xlsx', sarimaParams)}
              disabled={busyKey !== null}
              className="flex items-center justify-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-2 text-xs font-bold text-white transition-colors hover:bg-emerald-700 disabled:opacity-50"
            >
              <FileSpreadsheet size={15} />
              {busyKey === 'sar-xls' ? 'Calculando…' : 'Excel IA'}
            </button>
          </div>
        </div>

        {/* 3. Resumen de Auditoría y Control Interno */}
        <div className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
          <div className="flex-1 p-6">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-amber-100 bg-amber-50">
                <ShieldCheck className="text-amber-600" size={24} />
              </div>
              <span className="rounded-full bg-amber-50 px-2.5 py-1 text-[11px] font-bold text-amber-700">Auditoría</span>
            </div>
            <h3 className="mb-2 text-lg font-bold text-slate-800">Resumen de Auditoría y Control</h3>
            <p className="text-sm text-slate-600">
              Bitácora inmutable de triggers MySQL, gráficos por tabla y acción, arqueos de caja con diferencias, ventas anuladas y mermas valorizadas.
            </p>
          </div>
          <div className="grid grid-cols-2 gap-2 border-t border-slate-100 bg-slate-50 px-5 py-4">
            <button
              onClick={() => downloadReport('aud-pdf', '/reportes/auditoria/pdf', 'reporte_auditoria.pdf')}
              disabled={busyKey !== null}
              className="flex items-center justify-center gap-1.5 rounded-lg bg-slate-800 px-3 py-2 text-xs font-bold text-white transition-colors hover:bg-slate-900 disabled:opacity-50"
            >
              <FileText size={15} />
              {busyKey === 'aud-pdf' ? 'Generando…' : 'PDF'}
            </button>
            <button
              onClick={() => downloadReport('aud-xls', '/reportes/auditoria/excel', 'reporte_auditoria.xlsx')}
              disabled={busyKey !== null}
              className="flex items-center justify-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-2 text-xs font-bold text-white transition-colors hover:bg-emerald-700 disabled:opacity-50"
            >
              <FileSpreadsheet size={15} />
              {busyKey === 'aud-xls' ? 'Generando…' : 'Excel'}
            </button>
          </div>
        </div>

        {/* 4. Estado de Inventario PDF */}
        <div className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
          <div className="flex-1 p-6">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-red-100 bg-red-50">
                <Package className="text-red-600" size={24} />
              </div>
              <span className="rounded-full bg-red-50 px-2.5 py-1 text-[11px] font-bold text-red-700">Almacenes · ABC</span>
            </div>
            <h3 className="mb-2 text-lg font-bold text-slate-800">Estado de Inventario y Valorización</h3>
            <p className="text-sm text-slate-600">
              PDF ejecutivo con capital inmovilizado, gráfico de valorización por categoría, dona Pareto ABC y detalle multialmacén con estados ROP.
            </p>
          </div>
          <div className="border-t border-slate-100 bg-slate-50 px-5 py-4">
            <button
              onClick={() => downloadReport('inv-pdf', '/reportes/inventario/pdf', 'reporte_inventario.pdf')}
              disabled={busyKey !== null}
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-red-600 px-4 py-2 text-xs font-bold text-white transition-colors hover:bg-red-700 disabled:opacity-50"
            >
              <Download size={16} />
              {busyKey === 'inv-pdf' ? 'Generando PDF…' : 'Descargar Inventario (PDF)'}
            </button>
          </div>
        </div>

        {/* 5. Kardex Valorizado Excel */}
        <div className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
          <div className="flex-1 p-6">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-emerald-100 bg-emerald-50">
                <FileSpreadsheet className="text-emerald-600" size={24} />
              </div>
              <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-[11px] font-bold text-emerald-700">Kardex · XLSX</span>
            </div>
            <h3 className="mb-2 text-lg font-bold text-slate-800">Kardex Valorizado de Movimientos</h3>
            <p className="text-sm text-slate-600">
              Libro Excel con hoja de resumen gráfico por tipo de movimiento y hoja detallada con saldos anterior/posterior, costos y fórmulas de totales.
            </p>
          </div>
          <div className="border-t border-slate-100 bg-slate-50 px-5 py-4">
            <button
              onClick={() => downloadReport('kdx-xls', '/reportes/kardex/excel', 'reporte_kardex.xlsx')}
              disabled={busyKey !== null}
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-emerald-600 px-4 py-2 text-xs font-bold text-white transition-colors hover:bg-emerald-700 disabled:opacity-50"
            >
              <Download size={16} />
              {busyKey === 'kdx-xls' ? 'Generando Excel…' : 'Descargar Kardex (Excel)'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

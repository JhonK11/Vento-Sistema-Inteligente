import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  AlertCircle,
  ArrowRight,
  BrainCircuit,
  Calendar,
  Cloud,
  CloudRain,
  CloudSun,
  CreditCard,
  DollarSign,
  FileText,
  PackageX,
  ShoppingCart,
  Sparkles,
  Sun,
  TrendingUp,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { api } from '../lib/axios';
import { useAuthStore } from '../store/authStore';

interface KPIs {
  ventas_hoy: number;
  ventas_mes: number;
  capital_inmovilizado: number;
  stockouts: number;
  alertas_rop: number;
}

interface AlertaROP {
  sku: string;
  producto: string;
  almacen: string;
  stock_actual: number;
  punto_reorden: number;
  estado: string;
}

interface ABCData {
  categoria: string;
  count: number;
}

interface TendenciaData {
  fecha: string;
  total: number;
  unidades: number;
}

interface MetodoPagoItem {
  metodo: string;
  operaciones: number;
  total: number;
}

interface TopProducto {
  id_producto: number;
  sku: string;
  nombre: string;
  unidades: number;
  ingresos: number;
  utilidad: number;
}

interface FeriadosResp {
  proximo_feriado: { fecha: string; nombre: string; dias_restantes: number } | null;
}

interface ClimaResp {
  sedes: { sede: string; temperatura_c: number; condicion: string; icono: string }[];
}

const COLORS = ['#1D4ED8', '#10B981', '#F59E0B', '#EF4444'];
const METODO_COLORS: Record<string, string> = {
  EFECTIVO: 'bg-emerald-500',
  TARJETA: 'bg-blue-600',
  TRANSFERENCIA: 'bg-sky-500',
  CREDITO: 'bg-amber-500',
  OTRO: 'bg-slate-400',
};

function WeatherIcon({ tipo }: { tipo: string }) {
  if (tipo === 'sun') return <Sun size={15} className="text-amber-300" />;
  if (tipo === 'rain' || tipo === 'storm') return <CloudRain size={15} className="text-sky-300" />;
  if (tipo === 'cloud') return <Cloud size={15} className="text-slate-300" />;
  return <CloudSun size={15} className="text-amber-200" />;
}

export default function Dashboard() {
  const [dias, setDias] = useState<number>(14);
  const user = useAuthStore((s) => s.user);

  const { data: kpis, isLoading: loadKPIs } = useQuery<KPIs>({
    queryKey: ['dashboardKPIs', dias],
    queryFn: async () => (await api.get(`/dashboard/kpis?dias=${dias}`)).data,
  });

  const { data: alertas = [], isLoading: loadAlertas } = useQuery<AlertaROP[]>({
    queryKey: ['dashboardAlertas'],
    queryFn: async () => (await api.get('/dashboard/alertas-rop')).data,
  });

  const { data: abcData = [], isLoading: loadABC } = useQuery<ABCData[]>({
    queryKey: ['dashboardABC'],
    queryFn: async () => (await api.get('/dashboard/abc-resumen')).data,
  });

  const { data: tendencia = [], isLoading: loadTendencia } = useQuery<TendenciaData[]>({
    queryKey: ['dashboardTendencia', dias],
    queryFn: async () => (await api.get(`/dashboard/tendencia-ventas?dias=${dias}`)).data,
  });

  const { data: metodosPago = [] } = useQuery<MetodoPagoItem[]>({
    queryKey: ['dashboardMetodos', dias],
    queryFn: async () => (await api.get(`/dashboard/metodos-pago?dias=${dias}`)).data,
  });

  const { data: topProductos = [] } = useQuery<TopProducto[]>({
    queryKey: ['dashboardTopProds', dias],
    queryFn: async () => (await api.get(`/dashboard/top-productos?dias=${dias}&limit=5`)).data,
  });

  const { data: feriados } = useQuery<FeriadosResp>({
    queryKey: ['consultas-feriados'],
    queryFn: async () => (await api.get('/consultas/feriados')).data,
    staleTime: 1000 * 60 * 60 * 12,
  });

  const { data: clima } = useQuery<ClimaResp>({
    queryKey: ['consultas-clima-sedes'],
    queryFn: async () => (await api.get('/consultas/clima-sedes')).data,
    staleTime: 1000 * 60 * 30,
  });

  const isLoading = loadKPIs || loadAlertas || loadABC || loadTendencia;
  const totalMetodos = metodosPago.reduce((acc, m) => acc + m.total, 0);

  const hora = new Date().getHours();
  const saludo = hora < 12 ? 'Buenos días' : hora < 19 ? 'Buenas tardes' : 'Buenas noches';

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      {/* Banner Ejecutivo con Integraciones en Vivo (Feriados PE + Clima Sedes + Accesos Rápidos) */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-slate-900 via-blue-950 to-slate-900 p-6 text-white shadow-lg">
        <div className="pointer-events-none absolute -right-12 -top-12 h-56 w-56 rounded-full bg-sky-500/15 blur-3xl" />
        <div className="relative z-10 flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-sky-400/30 bg-sky-500/15 px-2.5 py-0.5 text-[11px] font-bold text-sky-300">
                <Sparkles size={12} /> VENTO ERP · Inteligencia en Vivo
              </span>
              {feriados?.proximo_feriado && (
                <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-400/30 bg-amber-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-amber-200">
                  <Calendar size={12} />
                  Próximo feriado PE: <strong>{feriados.proximo_feriado.nombre}</strong> (en {feriados.proximo_feriado.dias_restantes}d)
                </span>
              )}
            </div>
            <h2 className="text-2xl font-black tracking-tight sm:text-3xl">
              {saludo}, {user?.nombre?.split(' ')[0] || 'Equipo'}
            </h2>
            <p className="text-sm text-slate-300">
              Control consolidado de ventas, inventario multialmacén, alertas ROP y pronóstico estacional SARIMA.
            </p>
          </div>

          <div className="flex flex-col items-start gap-3 lg:items-end">
            {/* Clima en Sedes Logísticas (Open-Meteo) */}
            {clima?.sedes && clima.sedes.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {clima.sedes.map((s) => (
                  <div
                    key={s.sede}
                    className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/10 px-3 py-1.5 text-xs backdrop-blur-xs"
                    title={`${s.sede}: ${s.condicion}`}
                  >
                    <WeatherIcon tipo={s.icono} />
                    <span className="font-semibold text-slate-200">{s.sede}</span>
                    <span className="font-mono font-black text-white">{s.temperatura_c}°C</span>
                  </div>
                ))}
              </div>
            )}

            {/* Acciones rápidas + Selector de Período */}
            <div className="flex flex-wrap items-center gap-2">
              <Link
                to="/ventas/nueva"
                className="inline-flex items-center gap-1.5 rounded-xl bg-blue-600 px-3.5 py-2 text-xs font-bold text-white shadow-sm transition-colors hover:bg-blue-500"
              >
                <ShoppingCart size={14} /> Nueva Venta
              </Link>
              <Link
                to="/predicciones"
                className="inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-white/10 px-3.5 py-2 text-xs font-bold text-white transition-colors hover:bg-white/20"
              >
                <BrainCircuit size={14} className="text-amber-300" /> IA SARIMA
              </Link>
              <Link
                to="/reportes"
                className="inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-white/10 px-3.5 py-2 text-xs font-bold text-white transition-colors hover:bg-white/20"
              >
                <FileText size={14} className="text-sky-300" /> Reportes PDF/Excel
              </Link>
              <div className="flex items-center gap-1.5 rounded-xl border border-white/15 bg-white/10 px-3 py-2 text-xs">
                <Calendar size={14} className="text-sky-300" />
                <select
                  value={dias}
                  onChange={(e) => setDias(Number(e.target.value))}
                  className="cursor-pointer bg-transparent font-bold text-white outline-none"
                >
                  <option className="text-slate-900" value={7}>Últimos 7 días</option>
                  <option className="text-slate-900" value={14}>Últimos 14 días</option>
                  <option className="text-slate-900" value={30}>Últimos 30 días</option>
                  <option className="text-slate-900" value={90}>Últimos 3 meses</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      </div>

      {isLoading ? (
        <div className="flex h-64 items-center justify-center">
          <div className="h-12 w-12 animate-spin rounded-full border-b-2 border-blue-600" />
        </div>
      ) : (
        <>
          {/* Top 4 KPIs */}
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-4">
            <div className="group relative overflow-hidden rounded-2xl border border-slate-200 border-t-4 border-t-blue-600 bg-white p-5 shadow-xs transition-all hover:shadow-md">
              <div className="relative z-10 flex items-start justify-between">
                <div>
                  <h3 className="mb-1 text-xs font-bold uppercase tracking-wider text-slate-500">Capital Inmovilizado</h3>
                  <p className="text-2xl font-black text-slate-900 xl:text-3xl">
                    S/ {kpis?.capital_inmovilizado?.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) ?? '0.00'}
                  </p>
                </div>
                <div className="rounded-xl bg-blue-50 p-2.5 text-blue-600"><DollarSign size={22} /></div>
              </div>
              <Link to="/inventario" className="mt-3 inline-flex items-center gap-1 text-xs font-bold text-blue-600 hover:underline">
                Ver stock valorizado <ArrowRight size={13} />
              </Link>
            </div>

            <div className="group relative overflow-hidden rounded-2xl border border-slate-200 border-t-4 border-t-emerald-500 bg-white p-5 shadow-xs transition-all hover:shadow-md">
              <div className="relative z-10 flex items-start justify-between">
                <div>
                  <h3 className="mb-1 text-xs font-bold uppercase tracking-wider text-slate-500">Ventas ({dias} días)</h3>
                  <p className="text-2xl font-black text-emerald-700 xl:text-3xl">
                    S/ {kpis?.ventas_mes?.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) ?? '0.00'}
                  </p>
                </div>
                <div className="rounded-xl bg-emerald-50 p-2.5 text-emerald-600"><TrendingUp size={22} /></div>
              </div>
              <p className="mt-3 text-xs font-bold text-emerald-600">
                Hoy: S/ {kpis?.ventas_hoy?.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </p>
            </div>

            <div className="group relative overflow-hidden rounded-2xl border border-slate-200 border-t-4 border-t-amber-500 bg-white p-5 shadow-xs transition-all hover:shadow-md">
              <div className="relative z-10 flex items-start justify-between">
                <div>
                  <h3 className="mb-1 text-xs font-bold uppercase tracking-wider text-slate-500">Alertas ROP</h3>
                  <p className="text-2xl font-black text-amber-600 xl:text-3xl">{kpis?.alertas_rop ?? 0}</p>
                </div>
                <div className="rounded-xl bg-amber-50 p-2.5 text-amber-600"><AlertCircle size={22} /></div>
              </div>
              <Link to="/predicciones" className="mt-3 inline-flex items-center gap-1 text-xs font-bold text-amber-700 hover:underline">
                Plan sugerido IA <ArrowRight size={13} />
              </Link>
            </div>

            <div className="group relative overflow-hidden rounded-2xl border border-slate-200 border-t-4 border-t-red-500 bg-white p-5 shadow-xs transition-all hover:shadow-md">
              <div className="relative z-10 flex items-start justify-between">
                <div>
                  <h3 className="mb-1 text-xs font-bold uppercase tracking-wider text-slate-500">Quiebres / Stockouts</h3>
                  <p className="text-2xl font-black text-red-600 xl:text-3xl">{kpis?.stockouts ?? 0}</p>
                </div>
                <div className="rounded-xl bg-red-50 p-2.5 text-red-600"><PackageX size={22} /></div>
              </div>
              <p className="mt-3 text-xs font-medium text-slate-500">Registros en almacén con stock 0</p>
            </div>
          </div>

          {/* Fila Principal de Gráficos: Tendencia + ABC */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-2">
              <div className="mb-5 flex items-center justify-between">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Tendencia Diaria de Ventas ({dias} días)</h3>
                  <p className="text-xs text-slate-500">Ingresos brutos emitidos en Soles (PEN)</p>
                </div>
                <Link to="/ventas/historial" className="text-xs font-bold text-blue-600 hover:underline">
                  Ver historial
                </Link>
              </div>
              <div className="h-72 w-full">
                {tendencia.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={tendencia}>
                      <defs>
                        <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#1D4ED8" stopOpacity={0.28} />
                          <stop offset="95%" stopColor="#0284C7" stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
                      <XAxis dataKey="fecha" stroke="#94A3B8" fontSize={11} tickFormatter={(v) => String(v).slice(5)} tickMargin={8} />
                      <YAxis stroke="#94A3B8" fontSize={11} tickFormatter={(val) => `S/${val}`} />
                      <RechartsTooltip
                        contentStyle={{ borderRadius: '12px', border: '1px solid #E2E8F0', boxShadow: '0 8px 20px rgba(15,23,42,0.08)' }}
                        formatter={(value) => [`S/ ${Number(value).toLocaleString('es-PE', { minimumFractionDigits: 2 })}`, 'Ingreso']}
                        labelStyle={{ fontWeight: 'bold', color: '#0F172A', marginBottom: '4px' }}
                      />
                      <Area type="monotone" dataKey="total" stroke="#1D4ED8" strokeWidth={2.8} fillOpacity={1} fill="url(#colorTotal)" />
                    </AreaChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex h-full items-center justify-center text-slate-400">Sin datos de ventas en este periodo.</div>
                )}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
              <h3 className="text-base font-bold text-slate-900">Clasificación Pareto ABC</h3>
              <p className="mb-4 text-xs text-slate-500">Distribución vigente de SKUs</p>
              <div className="h-64 w-full">
                {abcData.some((d) => d.count > 0) ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={abcData} cx="50%" cy="50%" innerRadius={58} outerRadius={82} paddingAngle={5} dataKey="count" nameKey="categoria">
                        {abcData.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <RechartsTooltip
                        formatter={(value, name) => [`${value} SKUs`, `Categoría ${name}`]}
                        contentStyle={{ borderRadius: '12px', border: '1px solid #E2E8F0' }}
                      />
                      <Legend verticalAlign="bottom" height={32} iconType="circle" />
                    </PieChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex h-full items-center justify-center px-4 text-center text-sm text-slate-400">
                    Sin clasificación ABC procesada.
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Nueva Fila Analítica: Top 5 Productos + Métodos de Pago */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-2">
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Top 5 Productos por Ingresos ({dias} días)</h3>
                  <p className="text-xs text-slate-500">Productos líderes en facturación y aporte comercial</p>
                </div>
                <Link to="/reportes" className="text-xs font-bold text-blue-600 hover:underline">
                  Exportar ranking
                </Link>
              </div>
              <div className="h-64 w-full">
                {topProductos.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={topProductos.map((p) => ({ ...p, etiqueta: `${p.sku} · ${p.nombre.slice(0, 22)}` }))}
                      layout="vertical"
                      margin={{ left: 10, right: 20, top: 5, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E2E8F0" />
                      <XAxis type="number" stroke="#94A3B8" fontSize={11} tickFormatter={(v) => `S/${v}`} />
                      <YAxis type="category" dataKey="etiqueta" width={165} stroke="#475569" fontSize={11} />
                      <RechartsTooltip
                        formatter={(val) => [`S/ ${Number(val).toLocaleString('es-PE', { minimumFractionDigits: 2 })}`, 'Ingresos']}
                        contentStyle={{ borderRadius: '12px', border: '1px solid #E2E8F0' }}
                      />
                      <Bar dataKey="ingresos" radius={[0, 8, 8, 0]} fill="#0284C7" barSize={22} />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex h-full items-center justify-center text-sm text-slate-400">Sin ventas en el período.</div>
                )}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="mb-4 flex items-center gap-2">
                <CreditCard size={18} className="text-blue-600" />
                <div>
                  <h3 className="text-base font-bold text-slate-900">Mix de Métodos de Pago</h3>
                  <p className="text-xs text-slate-500">Últimos {dias} días</p>
                </div>
              </div>
              <div className="space-y-4">
                {metodosPago.length === 0 ? (
                  <p className="py-10 text-center text-sm text-slate-400">Sin operaciones en el período.</p>
                ) : (
                  metodosPago.map((m) => {
                    const pct = totalMetodos > 0 ? (m.total / totalMetodos) * 100 : 0;
                    return (
                      <div key={m.metodo} className="space-y-1.5">
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-bold text-slate-700">
                            {m.metodo} <span className="font-normal text-slate-400">({m.operaciones} ops)</span>
                          </span>
                          <span className="font-mono font-bold text-slate-900">
                            S/ {m.total.toLocaleString('es-PE', { minimumFractionDigits: 2 })} ({pct.toFixed(1)}%)
                          </span>
                        </div>
                        <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                          <div
                            className={`h-full rounded-full ${METODO_COLORS[m.metodo] || 'bg-blue-500'}`}
                            style={{ width: `${Math.max(3, pct)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          </div>

          {/* Tabla de Alertas Operativas ROP */}
          <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 bg-slate-50 px-6 py-4">
              <div>
                <h3 className="text-base font-bold text-slate-900">Alertas Operativas (ROP & Stockouts)</h3>
                <p className="text-xs text-slate-500">Productos prioritarios que requieren reabastecimiento inmediato</p>
              </div>
              <Link to="/importaciones" className="inline-flex items-center gap-1 text-xs font-bold text-blue-600 hover:text-blue-700">
                Ver Módulo de Compras <ArrowRight size={15} />
              </Link>
            </div>
            {alertas.length === 0 ? (
              <div className="p-12 text-center font-medium text-slate-500">
                No hay alertas de stock. Inventario en niveles óptimos.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-slate-100">
                  <thead className="bg-white">
                    <tr>
                      <th className="px-6 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">SKU / Producto</th>
                      <th className="px-6 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">Almacén</th>
                      <th className="px-6 py-3.5 text-right text-xs font-semibold uppercase tracking-wider text-slate-500">Stock Actual</th>
                      <th className="px-6 py-3.5 text-right text-xs font-semibold uppercase tracking-wider text-slate-500">Punto Reorden</th>
                      <th className="px-6 py-3.5 text-center text-xs font-semibold uppercase tracking-wider text-slate-500">Severidad</th>
                      <th className="px-6 py-3.5 text-right text-xs font-semibold uppercase tracking-wider text-slate-500">Acción</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-50 bg-white">
                    {alertas.map((alerta, idx) => {
                      const isStockout = alerta.estado === 'STOCKOUT';
                      return (
                        <tr key={idx} className="transition-colors hover:bg-slate-50/70">
                          <td className="whitespace-nowrap px-6 py-3.5">
                            <p className="font-mono text-xs font-bold text-blue-700">{alerta.sku}</p>
                            <p className="w-56 truncate text-xs text-slate-600">{alerta.producto}</p>
                          </td>
                          <td className="whitespace-nowrap px-6 py-3.5">
                            <span className="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700">
                              {alerta.almacen}
                            </span>
                          </td>
                          <td className={`whitespace-nowrap px-6 py-3.5 text-right font-black ${isStockout ? 'text-red-600' : 'text-amber-600'}`}>
                            {alerta.stock_actual}
                          </td>
                          <td className="whitespace-nowrap px-6 py-3.5 text-right font-medium text-slate-600">
                            {alerta.punto_reorden}
                          </td>
                          <td className="whitespace-nowrap px-6 py-3.5 text-center">
                            <span
                              className={`inline-flex items-center rounded-md border px-2.5 py-0.5 text-[11px] font-bold ${
                                isStockout
                                  ? 'border-red-100 bg-red-50 text-red-600'
                                  : 'border-amber-100 bg-amber-50 text-amber-600'
                              }`}
                            >
                              {alerta.estado}
                            </span>
                          </td>
                          <td className="whitespace-nowrap px-6 py-3.5 text-right">
                            <Link
                              to="/importaciones"
                              className="inline-flex items-center justify-center rounded-lg border border-blue-600 px-3 py-1.5 text-xs font-bold text-blue-600 transition-colors hover:bg-blue-600 hover:text-white"
                            >
                              Pedir
                            </Link>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}

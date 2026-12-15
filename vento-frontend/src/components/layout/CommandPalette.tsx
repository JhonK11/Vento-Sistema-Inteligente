import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  BrainCircuit,
  FileText,
  Package,
  Receipt,
  Search,
  ShoppingCart,
  Truck,
  UserCheck,
  X,
} from 'lucide-react';
import { api } from '../../lib/axios';
import { soles } from '../../lib/formato';

interface SearchResult {
  productos: { id_producto: number; sku: string; nombre: string; stock_actual: number }[];
  clientes: { id_cliente: number; tipo_documento: string; numero_documento: string; nombre_razon_social: string }[];
  proveedores: { id_proveedor: number; razon_social: string; pais: string; moneda_preferida: string }[];
  ventas: { id_venta: number; numero_venta: string; total: number; estado: string; cliente: string | null }[];
}

const ACCESOS_RAPIDOS = [
  { label: 'Panel Ejecutivo (Dashboard)', to: '/', icon: Package, roles: ['ADMINISTRADOR', 'GERENCIA'] },
  { label: 'Nueva Venta (POS)', to: '/ventas/nueva', icon: ShoppingCart, roles: ['ADMINISTRADOR', 'VENTAS'] },
  { label: 'Pronóstico IA (SARIMA / ROP)', to: '/predicciones', icon: BrainCircuit, roles: ['ADMINISTRADOR', 'GERENCIA', 'ALMACEN', 'COMPRAS'] },
  { label: 'Centro de Reportes PDF / Excel', to: '/reportes', icon: FileText, roles: ['ADMINISTRADOR', 'GERENCIA'] },
  { label: 'Catálogo Visual de Productos', to: '/catalogo', icon: Package, roles: ['ADMINISTRADOR', 'GERENCIA', 'ALMACEN', 'COMPRAS', 'VENTAS'] },
  { label: 'Proveedores e Importaciones', to: '/proveedores', icon: Truck, roles: ['ADMINISTRADOR', 'COMPRAS'] },
];

export default function CommandPalette({
  open,
  onClose,
  rol,
}: {
  open: boolean;
  onClose: () => void;
  rol: string;
}) {
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && open) onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [open, onClose]);

  const { data, isFetching } = useQuery<SearchResult>({
    queryKey: ['busqueda-global', query.trim()],
    queryFn: async () => (await api.get('/utilidades/buscar', { params: { q: query.trim() } })).data,
    enabled: open && query.trim().length >= 2,
    staleTime: 10_000,
  });

  if (!open) return null;

  const go = (path: string) => {
    setQuery('');
    onClose();
    navigate(path);
  };

  const quick = ACCESOS_RAPIDOS.filter(
    (a) => a.roles.includes(rol) && (!query.trim() || a.label.toLowerCase().includes(query.toLowerCase())),
  );

  const hasResults =
    data &&
    (data.productos.length > 0 ||
      data.clientes.length > 0 ||
      data.proveedores.length > 0 ||
      data.ventas.length > 0);

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center bg-slate-900/50 p-4 pt-20 backdrop-blur-xs"
      onClick={onClose}
    >
      <div
        className="w-full max-w-2xl overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-3 border-b border-slate-200 px-4 py-3.5">
          <Search size={19} className="text-blue-600" />
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar productos (SKU, nombre), clientes, proveedores, ventas o ir a un módulo…"
            className="flex-1 bg-transparent text-sm font-medium text-slate-800 placeholder-slate-400 outline-none"
          />
          <kbd className="hidden rounded border border-slate-200 bg-slate-100 px-1.5 py-0.5 text-[10px] font-bold text-slate-500 sm:inline">
            ESC
          </kbd>
          <button type="button" onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600">
            <X size={18} />
          </button>
        </div>

        <div className="max-h-[65vh] overflow-y-auto p-3 space-y-4">
          {query.trim().length >= 2 && isFetching && (
            <p className="py-4 text-center text-xs font-semibold text-slate-400">Buscando en tiempo real…</p>
          )}

          {data && data.productos.length > 0 && (
            <div>
              <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-slate-400">Productos</p>
              <div className="space-y-1">
                {data.productos.map((p) => (
                  <button
                    key={p.id_producto}
                    type="button"
                    onClick={() => go(`/productos/${p.id_producto}`)}
                    className="flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-sm hover:bg-blue-50"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <Package size={16} className="shrink-0 text-blue-600" />
                      <span className="font-mono text-xs font-bold text-blue-700">{p.sku}</span>
                      <span className="truncate font-medium text-slate-800">{p.nombre}</span>
                    </div>
                    <span className="shrink-0 rounded-full bg-slate-100 px-2 py-0.5 text-xs font-bold text-slate-600">
                      Stock: {p.stock_actual}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {data && data.ventas.length > 0 && (
            <div>
              <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-slate-400">Ventas</p>
              <div className="space-y-1">
                {data.ventas.map((v) => (
                  <button
                    key={v.id_venta}
                    type="button"
                    onClick={() => go('/ventas/historial')}
                    className="flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-sm hover:bg-emerald-50"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <Receipt size={16} className="shrink-0 text-emerald-600" />
                      <span className="font-mono text-xs font-bold text-slate-800">{v.numero_venta}</span>
                      <span className="truncate text-xs text-slate-500">{v.cliente || 'Cliente General'}</span>
                    </div>
                    <span className="font-bold text-emerald-700">{soles(v.total)}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {data && data.clientes.length > 0 && (
            <div>
              <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-slate-400">Clientes</p>
              <div className="space-y-1">
                {data.clientes.map((c) => (
                  <button
                    key={c.id_cliente}
                    type="button"
                    onClick={() => go('/ventas/historial')}
                    className="flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-sm hover:bg-slate-50"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <UserCheck size={16} className="shrink-0 text-indigo-600" />
                      <span className="truncate font-medium text-slate-800">{c.nombre_razon_social}</span>
                    </div>
                    <span className="font-mono text-xs text-slate-500">
                      {c.tipo_documento}: {c.numero_documento}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {data && data.proveedores.length > 0 && (
            <div>
              <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-slate-400">Proveedores</p>
              <div className="space-y-1">
                {data.proveedores.map((pr) => (
                  <button
                    key={pr.id_proveedor}
                    type="button"
                    onClick={() => go('/proveedores')}
                    className="flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-sm hover:bg-slate-50"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <Truck size={16} className="shrink-0 text-amber-600" />
                      <span className="truncate font-medium text-slate-800">{pr.razon_social}</span>
                    </div>
                    <span className="text-xs font-semibold text-slate-500">
                      {pr.pais} · {pr.moneda_preferida}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {query.trim().length >= 2 && !isFetching && !hasResults && quick.length === 0 && (
            <p className="py-6 text-center text-sm text-slate-400">
              No se encontraron coincidencias para "{query}".
            </p>
          )}

          {quick.length > 0 && (
            <div>
              <p className="px-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-slate-400">
                Accesos rápidos
              </p>
              <div className="grid grid-cols-1 gap-1 sm:grid-cols-2">
                {quick.map((item) => {
                  const Icon = item.icon;
                  return (
                    <button
                      key={item.to}
                      type="button"
                      onClick={() => go(item.to)}
                      className="flex items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs font-bold text-slate-700 hover:bg-blue-50 hover:text-blue-700"
                    >
                      <Icon size={15} className="text-blue-600" />
                      {item.label}
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

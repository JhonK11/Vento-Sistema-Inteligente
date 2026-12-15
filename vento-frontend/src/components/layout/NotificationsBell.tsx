import { useState, useRef, useEffect } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, Bell, Check, CheckCircle2, Clock } from 'lucide-react';
import { Link } from 'react-router-dom';
import { api } from '../../lib/axios';
import { useUIStore } from '../../store/uiStore';

interface AlertaItem {
  id_alerta: number;
  tipo: string;
  prioridad: 'CRITICA' | 'ALTA' | 'MEDIA' | 'BAJA';
  mensaje: string;
  estado: string;
  fecha: string;
  sku?: string;
  almacen?: string;
}

interface ResumenAlertas {
  abiertas: number;
  criticas: number;
  altas: number;
  medias: number;
}

export default function NotificationsBell({ rol }: { rol: string }) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const queryClient = useQueryClient();
  const addToast = useUIStore((s) => s.addToast);
  const puedeAtender = ['ADMINISTRADOR', 'GERENCIA', 'ALMACEN', 'COMPRAS'].includes(rol);

  useEffect(() => {
    const close = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', close);
    return () => document.removeEventListener('mousedown', close);
  }, []);

  const { data: resumen } = useQuery<ResumenAlertas>({
    queryKey: ['alertas-resumen'],
    queryFn: async () => (await api.get('/alertas/resumen')).data,
    refetchInterval: 60_000,
  });

  const { data: alertas = [], isLoading } = useQuery<AlertaItem[]>({
    queryKey: ['alertas-lista'],
    queryFn: async () => (await api.get('/alertas', { params: { estado: 'ABIERTA', limit: 15 } })).data,
    enabled: open,
  });

  const atenderMutation = useMutation({
    mutationFn: async (id: number) => api.put(`/alertas/${id}/estado`, { estado: 'ATENDIDA' }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['alertas-resumen'] });
      void queryClient.invalidateQueries({ queryKey: ['alertas-lista'] });
      addToast('Alerta marcada como atendida.', 'success');
    },
  });

  const badgeStyle = (p: string) => {
    if (p === 'CRITICA') return 'bg-red-100 text-red-700 border-red-200';
    if (p === 'ALTA') return 'bg-orange-100 text-orange-700 border-orange-200';
    return 'bg-amber-100 text-amber-700 border-amber-200';
  };

  const count = resumen?.abiertas || 0;

  return (
    <div className="relative" ref={ref}>
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="relative flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 transition-colors hover:border-blue-300 hover:bg-blue-50 hover:text-blue-700"
        title="Centro de alertas operativas"
      >
        <Bell size={19} />
        {count > 0 && (
          <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-black text-white shadow-xs">
            {count > 99 ? '99+' : count}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 z-40 mt-2 w-96 max-w-[92vw] overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl">
          <div className="flex items-center justify-between border-b border-slate-100 bg-slate-900 px-4 py-3 text-white">
            <div>
              <h3 className="text-sm font-bold">Centro de Alertas Operativas</h3>
              <p className="text-[11px] text-slate-300">
                {resumen?.criticas || 0} críticas · {resumen?.altas || 0} altas · {resumen?.medias || 0} medias
              </p>
            </div>
            {puedeAtender && (
              <Link
                to="/predicciones"
                onClick={() => setOpen(false)}
                className="rounded-lg bg-blue-600 px-2.5 py-1 text-[11px] font-bold text-white hover:bg-blue-500"
              >
                Ver IA ROP
              </Link>
            )}
          </div>

          <div className="max-h-96 divide-y divide-slate-100 overflow-y-auto">
            {isLoading ? (
              <p className="p-6 text-center text-xs text-slate-400">Cargando alertas…</p>
            ) : alertas.length === 0 ? (
              <div className="flex flex-col items-center gap-2 p-8 text-center">
                <CheckCircle2 className="text-emerald-500" size={28} />
                <p className="text-sm font-bold text-slate-700">Sin alertas pendientes</p>
                <p className="text-xs text-slate-400">El inventario y los vencimientos están bajo control.</p>
              </div>
            ) : (
              alertas.map((a) => (
                <div key={a.id_alerta} className="flex items-start gap-3 p-3.5 hover:bg-slate-50">
                  <div className="mt-0.5 rounded-lg bg-red-50 p-1.5 text-red-600">
                    <AlertTriangle size={14} />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-1.5">
                      <span className={`rounded border px-1.5 py-0.5 text-[10px] font-black ${badgeStyle(a.prioridad)}`}>
                        {a.prioridad}
                      </span>
                      <span className="truncate text-[10px] font-bold uppercase text-slate-400">
                        {a.tipo.replaceAll('_', ' ')}
                      </span>
                    </div>
                    <p className="mt-1 text-xs font-medium leading-snug text-slate-700">{a.mensaje}</p>
                    <div className="mt-1.5 flex items-center justify-between text-[10px] text-slate-400">
                      <span className="inline-flex items-center gap-1">
                        <Clock size={11} />
                        {a.almacen || 'General'}
                      </span>
                      {puedeAtender && (
                        <button
                          type="button"
                          onClick={() => atenderMutation.mutate(a.id_alerta)}
                          disabled={atenderMutation.isPending}
                          className="inline-flex items-center gap-1 rounded-md bg-emerald-50 px-2 py-0.5 font-bold text-emerald-700 hover:bg-emerald-100"
                        >
                          <Check size={11} /> Atender
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}

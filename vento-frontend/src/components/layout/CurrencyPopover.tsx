import { useEffect, useRef, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ArrowRightLeft, Globe2 } from 'lucide-react';
import { api } from '../../lib/axios';

interface TipoCambio {
  compra: number;
  venta: number;
  fecha: string;
  fuente: string;
  online: boolean;
}

interface DivisasResp {
  actualizado: string;
  fuente: string;
  online: boolean;
  divisas: { codigo: string; nombre: string; simbolo: string; pen_por_unidad: number; unidades_por_pen: number }[];
}

export default function CurrencyPopover({ tipoCambio }: { tipoCambio?: TipoCambio }) {
  const [open, setOpen] = useState(false);
  const [monto, setMonto] = useState('100');
  const [moneda, setMoneda] = useState('USD');
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const close = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', close);
    return () => document.removeEventListener('mousedown', close);
  }, []);

  const { data: divisas } = useQuery<DivisasResp>({
    queryKey: ['divisas-internacionales'],
    queryFn: async () => (await api.get('/consultas/divisas')).data,
    enabled: open,
    staleTime: 1000 * 60 * 30,
  });

  if (!tipoCambio) return null;

  const sel = divisas?.divisas.find((d) => d.codigo === moneda);
  const numMonto = Math.max(0, Number(monto) || 0);
  const enSoles = sel ? numMonto * sel.pen_por_unidad : numMonto * tipoCambio.venta;

  return (
    <div className="relative hidden lg:block" ref={ref}>
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="flex items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs text-slate-600 shadow-2xs transition-colors hover:border-blue-300 hover:bg-blue-50/50"
        title={`Click para abrir conversor multi-divisa • ${tipoCambio.fuente}`}
      >
        <span className="flex items-center gap-1.5">
          <span className={`h-2 w-2 rounded-full ${tipoCambio.online ? 'bg-emerald-500 animate-pulse' : 'bg-amber-400'}`} />
          <span className="font-bold text-slate-700">USD:</span>
        </span>
        <span className="font-mono text-slate-600">
          C: <strong className="text-slate-900">S/ {tipoCambio.compra.toFixed(3)}</strong>
        </span>
        <span className="text-slate-300">|</span>
        <span className="font-mono text-slate-600">
          V: <strong className="text-slate-900">S/ {tipoCambio.venta.toFixed(3)}</strong>
        </span>
        <Globe2 size={14} className="text-blue-600" />
      </button>

      {open && (
        <div className="absolute right-0 z-40 mt-2 w-80 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl">
          <div className="bg-slate-900 px-4 py-3 text-white">
            <p className="text-xs font-bold uppercase tracking-wider text-sky-300">Divisas para Importación</p>
            <p className="text-[11px] text-slate-300">{divisas?.fuente || tipoCambio.fuente}</p>
          </div>

          <div className="space-y-3 p-4">
            {/* Conversor rápido */}
            <div className="rounded-xl border border-blue-100 bg-blue-50/60 p-3 space-y-2">
              <div className="flex items-center gap-1.5 text-[11px] font-bold text-blue-800">
                <ArrowRightLeft size={13} /> Conversor rápido a Soles (PEN)
              </div>
              <div className="flex gap-2">
                <input
                  type="number"
                  min="0"
                  step="any"
                  value={monto}
                  onChange={(e) => setMonto(e.target.value)}
                  className="w-full rounded-lg border border-blue-200 bg-white px-2.5 py-1.5 text-xs font-bold text-slate-800 outline-none"
                />
                <select
                  value={moneda}
                  onChange={(e) => setMoneda(e.target.value)}
                  className="rounded-lg border border-blue-200 bg-white px-2 py-1.5 text-xs font-bold text-slate-800"
                >
                  {(divisas?.divisas || [{ codigo: 'USD' }]).map((d) => (
                    <option key={d.codigo} value={d.codigo}>
                      {d.codigo}
                    </option>
                  ))}
                </select>
              </div>
              <p className="text-right text-sm font-black text-blue-900">
                = S/ {enSoles.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </p>
            </div>

            {/* Tabla de tasas */}
            <div className="divide-y divide-slate-100 text-xs">
              {(divisas?.divisas || []).map((d) => (
                <div key={d.codigo} className="flex items-center justify-between py-2">
                  <div>
                    <span className="font-mono font-bold text-slate-800">{d.codigo}</span>
                    <span className="ml-1.5 text-slate-500">{d.nombre}</span>
                  </div>
                  <span className="font-mono font-bold text-emerald-700">S/ {d.pen_por_unidad.toFixed(3)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

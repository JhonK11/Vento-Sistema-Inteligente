import { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, QrCode } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/axios';
import { useUIStore } from '../store/uiStore';
import { apiError } from '../lib/apiError';

interface Movimiento {
  fecha: string;
  tipo_movimiento: string;
  cantidad: number;
  stock_anterior: number;
  stock_posterior: number;
  costo_unitario: number;
}

export default function ProductoDetalle() {
  const { id } = useParams();
  const addToast = useUIStore((s) => s.addToast);
  const [imprimiendo, setImprimiendo] = useState(false);

  const { data: movimientos = [] } = useQuery<Movimiento[]>({
    queryKey: ['movimientos', id],
    queryFn: async () => (await api.get(`/productos/${id}/movimientos`)).data,
  });

  const descargarEtiqueta = async () => {
    if (!id) return;
    setImprimiendo(true);
    try {
      const { data } = await api.get(`/utilidades/productos/${id}/etiqueta-pdf`, { responseType: 'blob' });
      const url = URL.createObjectURL(new Blob([data], { type: 'application/pdf' }));
      window.open(url, '_blank', 'noopener,noreferrer');
      setTimeout(() => URL.revokeObjectURL(url), 15_000);
    } catch (err) {
      addToast(apiError(err, 'No se pudo generar la etiqueta QR.'), 'error');
    } finally {
      setImprimiendo(false);
    }
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="flex items-center gap-3">
          <Link to="/kardex" className="rounded-xl border border-slate-200 p-2 text-slate-600 transition-colors hover:bg-slate-100">
            <ArrowLeft size={20} />
          </Link>
          <div>
            <h2 className="text-xl font-black text-slate-900">Kardex de Movimientos (Producto #{id})</h2>
            <p className="text-xs text-slate-500">Historial cronológico de entradas, salidas y costo unitario</p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => void descargarEtiqueta()}
          disabled={imprimiendo}
          className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white transition-colors hover:bg-blue-700 disabled:opacity-50"
        >
          <QrCode size={16} />
          {imprimiendo ? 'Generando etiqueta…' : 'Etiqueta QR / Barras (PDF)'}
        </button>
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200">
            <thead className="bg-slate-50">
              <tr>
                <th className="px-6 py-3.5 text-left text-xs font-bold uppercase tracking-wider text-slate-500">Fecha</th>
                <th className="px-6 py-3.5 text-left text-xs font-bold uppercase tracking-wider text-slate-500">Movimiento</th>
                <th className="px-6 py-3.5 text-right text-xs font-bold uppercase tracking-wider text-slate-500">Cantidad</th>
                <th className="px-6 py-3.5 text-right text-xs font-bold uppercase tracking-wider text-slate-500">Stock Anterior</th>
                <th className="px-6 py-3.5 text-right text-xs font-bold uppercase tracking-wider text-slate-500">Stock Posterior</th>
                <th className="px-6 py-3.5 text-right text-xs font-bold uppercase tracking-wider text-slate-500">Costo Unit.</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {movimientos.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-6 py-10 text-center text-sm text-slate-400">
                    No hay movimientos registrados.
                  </td>
                </tr>
              ) : (
                movimientos.map((m, idx) => (
                  <tr key={idx} className="transition-colors hover:bg-slate-50">
                    <td className="whitespace-nowrap px-6 py-3.5 text-sm font-medium text-slate-800">
                      {new Date(m.fecha).toLocaleString('es-PE')}
                    </td>
                    <td className="whitespace-nowrap px-6 py-3.5 text-sm">
                      <span
                        className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${
                          m.tipo_movimiento === 'COMPRA' || m.tipo_movimiento.includes('ENTRADA')
                            ? 'bg-emerald-50 text-emerald-700'
                            : 'bg-amber-50 text-amber-700'
                        }`}
                      >
                        {m.tipo_movimiento}
                      </span>
                    </td>
                    <td className="whitespace-nowrap px-6 py-3.5 text-right text-sm font-bold text-slate-900">{m.cantidad}</td>
                    <td className="whitespace-nowrap px-6 py-3.5 text-right text-sm text-slate-500">{m.stock_anterior}</td>
                    <td className="whitespace-nowrap px-6 py-3.5 text-right text-sm font-semibold text-slate-700">{m.stock_posterior}</td>
                    <td className="whitespace-nowrap px-6 py-3.5 text-right font-mono text-sm text-slate-700">
                      S/ {Number(m.costo_unitario || 0).toFixed(2)}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

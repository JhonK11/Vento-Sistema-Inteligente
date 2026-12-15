import type { ReactNode } from 'react';
import { useEffect, useState } from 'react';
import {
  ArrowLeftRight,
  Banknote,
  Box,
  BrainCircuit,
  ChevronDown,
  ChevronRight,
  ClipboardList,
  FileSearch,
  FileText,
  Home,
  LayoutDashboard,
  LogOut,
  Menu,
  Monitor,
  Package,
  Scissors,
  Search,
  Settings,
  ShoppingCart,
  Tag,
  Truck,
  Users,
  X,
} from 'lucide-react';
import { NavLink, useLocation } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import { useQuery } from '@tanstack/react-query';
import { useAuthStore } from '../../store/authStore';
import type { User } from '../../store/authStore';
import { RequireRole } from '../auth/RequireRole';
import { api } from '../../lib/axios';
import CommandPalette from './CommandPalette';
import NotificationsBell from './NotificationsBell';
import CurrencyPopover from './CurrencyPopover';

interface MainLayoutProps {
  children: ReactNode;
  user: User;
}

const PAGE_TITLES: Record<string, string> = {
  '/': 'Panel Ejecutivo de Control',
  '/reportes': 'Centro de Reportes, Auditoría e IA',
  '/predicciones': 'Pronóstico IA (SARIMA / ROP)',
  '/inventario': 'Stock Disponible Multialmacén',
  '/catalogo': 'Catálogo Visual de Productos',
  '/kardex': 'Kardex Valorizado',
  '/movimientos': 'Movimientos y Traslados',
  '/caja': 'Caja y Arqueo de Turnos',
  '/ventas/nueva': 'Punto de Venta (POS)',
  '/ventas/historial': 'Historial de Ventas',
  '/proveedores': 'Directorio de Proveedores',
  '/importaciones': 'Compras e Importaciones',
  '/usuarios': 'Gestión de Usuarios y Roles',
  '/configuracion': 'Configuración del ERP',
};

export default function MainLayout({ children, user }: MainLayoutProps) {
  const logout = useAuthStore((state) => state.logout);
  const location = useLocation();
  const [isCatalogOpen, setIsCatalogOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);

  // Atajo global Ctrl+K / Cmd+K para abrir la paleta de comandos
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setCmdOpen((v) => !v);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all ${
      isActive
        ? 'bg-gradient-to-r from-blue-600 to-sky-600 text-white shadow-md shadow-blue-950/30'
        : 'text-slate-300 hover:bg-slate-800/80 hover:text-white'
    }`;

  const isCajero = user?.rol_nombre === 'VENTAS';
  const initial = user?.nombre ? user.nombre.charAt(0).toUpperCase() : 'U';
  const roleName = user?.rol_nombre || 'Usuario';

  const { data: categorias = [] } = useQuery<{ id_categoria: number; nombre: string }[]>({
    queryKey: ['categorias'],
    queryFn: async () => (await api.get('/categorias')).data,
  });

  // Desduplicar categorías con el mismo nombre para el filtro rápido del sidebar
  const categoriasUnicas = categorias.filter(
    (cat, idx, arr) => arr.findIndex((c) => c.nombre.toLowerCase() === cat.nombre.toLowerCase()) === idx,
  );

  const { data: tipoCambio } = useQuery({
    queryKey: ['tipo-cambio-navbar'],
    queryFn: async () => (await api.get('/consultas/tipo-cambio')).data,
    staleTime: 1000 * 60 * 30,
  });

  const getCategoryIcon = (name: string) => {
    const n = name.toLowerCase();
    if (n.includes('tecno') || n.includes('compu')) return <Monitor size={15} />;
    if (n.includes('hogar')) return <Home size={15} />;
    if (n.includes('belleza')) return <Scissors size={15} />;
    return <Box size={15} />;
  };

  const pageTitle = PAGE_TITLES[location.pathname] || (isCajero ? 'Punto de Venta' : 'Sistema Integrado VENTO');

  const closeMobile = () => setMobileMenuOpen(false);

  const sidebarContent = (
    <div className="flex h-full flex-col bg-slate-900 text-slate-100">
      {/* Brand */}
      <div className="flex h-20 items-center justify-between border-b border-slate-800 px-5">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-sky-400 shadow-lg shadow-blue-900/40">
            <span className="text-xl font-black leading-none text-white">V</span>
          </div>
          <div className="flex flex-col">
            <span className="text-lg font-black tracking-tight text-white leading-none">
              VENTO<span className="text-sky-400">.</span>
            </span>
            <span className="mt-1 text-[10px] font-bold uppercase tracking-widest text-slate-400">
              ERP & IA Logística
            </span>
          </div>
        </div>
        <button
          type="button"
          onClick={closeMobile}
          className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white lg:hidden"
        >
          <X size={20} />
        </button>
      </div>

      {/* Navigation */}
      <nav className="custom-scrollbar flex-1 space-y-1 overflow-y-auto p-3.5">
        <RequireRole roles={['ADMINISTRADOR', 'GERENCIA', 'ALMACEN', 'COMPRAS']}>
          <div className="px-3 pb-1 pt-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
            Inteligencia
          </div>
        </RequireRole>
        <RequireRole roles={['ADMINISTRADOR', 'GERENCIA']}>
          <NavLink to="/" onClick={closeMobile} className={navLinkClass}>
            <LayoutDashboard size={18} /> Dashboard
          </NavLink>
          <NavLink to="/reportes" onClick={closeMobile} className={navLinkClass}>
            <FileText size={18} /> Reportes & Auditoría
          </NavLink>
        </RequireRole>

        <RequireRole roles={['ADMINISTRADOR', 'GERENCIA', 'ALMACEN', 'COMPRAS']}>
          <NavLink to="/predicciones" onClick={closeMobile} className={navLinkClass}>
            <BrainCircuit size={18} className="text-amber-400" /> Pronóstico IA SARIMA
          </NavLink>
        </RequireRole>

        <RequireRole roles={['ADMINISTRADOR', 'VENTAS', 'GERENCIA']}>
          <div className="px-3 pb-1 pt-4 text-[10px] font-bold uppercase tracking-widest text-slate-500">
            Comercial & POS
          </div>
          <NavLink to="/caja" onClick={closeMobile} className={navLinkClass}>
            <Banknote size={18} /> Caja y Arqueo
          </NavLink>
          <NavLink to="/ventas/historial" onClick={closeMobile} className={navLinkClass}>
            <FileSearch size={18} /> Historial de Ventas
          </NavLink>
        </RequireRole>
        <RequireRole roles={['ADMINISTRADOR', 'VENTAS']}>
          <NavLink to="/ventas/nueva" onClick={closeMobile} className={navLinkClass}>
            <ShoppingCart size={18} /> Nueva Venta (POS)
          </NavLink>
        </RequireRole>

        <div className="px-3 pb-1 pt-4 text-[10px] font-bold uppercase tracking-widest text-slate-500">
          Logística & Catálogo
        </div>
        <NavLink to="/inventario" onClick={closeMobile} className={navLinkClass}>
          <ClipboardList size={18} /> Stock Disponible
        </NavLink>

        <RequireRole roles={['ADMINISTRADOR', 'ALMACEN', 'GERENCIA']}>
          <NavLink to="/kardex" onClick={closeMobile} className={navLinkClass}>
            <Package size={18} /> Kardex Valorizado
          </NavLink>
          <NavLink to="/movimientos" onClick={closeMobile} className={navLinkClass}>
            <ArrowLeftRight size={18} /> Movimientos
          </NavLink>
        </RequireRole>

        <RequireRole roles={['ADMINISTRADOR', 'COMPRAS']}>
          <NavLink to="/proveedores" onClick={closeMobile} className={navLinkClass}>
            <Truck size={18} /> Proveedores
          </NavLink>
          <NavLink to="/importaciones" onClick={closeMobile} className={navLinkClass}>
            <ShoppingCart size={18} /> Compras / Import.
          </NavLink>
        </RequireRole>

        <div>
          <button
            type="button"
            onClick={() => setIsCatalogOpen(!isCatalogOpen)}
            className="flex w-full items-center justify-between rounded-xl px-3 py-2.5 text-sm font-semibold text-slate-300 transition-colors hover:bg-slate-800/80 hover:text-white"
          >
            <div className="flex items-center gap-3">
              <Tag size={18} />
              <span>Catálogo Visual</span>
            </div>
            {isCatalogOpen ? <ChevronDown size={15} /> : <ChevronRight size={15} />}
          </button>

          <AnimatePresence>
            {isCatalogOpen && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                className="ml-4 mt-1 space-y-0.5 overflow-hidden border-l border-slate-700 pl-3"
              >
                <NavLink
                  to="/catalogo"
                  end
                  onClick={closeMobile}
                  className={({ isActive }) =>
                    `flex items-center gap-2.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-colors ${
                      isActive && (!location.search || location.search === '?cat=Todos')
                        ? 'bg-blue-600/30 text-sky-300'
                        : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                    }`
                  }
                >
                  <Box size={14} /> Todos los productos
                </NavLink>
                {categoriasUnicas.map((cat) => (
                  <NavLink
                    key={cat.id_categoria}
                    to={`/catalogo?cat=${encodeURIComponent(cat.nombre)}`}
                    onClick={closeMobile}
                    className={({ isActive }) =>
                      `flex items-center gap-2.5 rounded-lg px-2.5 py-1.5 text-xs font-medium transition-colors ${
                        isActive && location.search.includes(encodeURIComponent(cat.nombre))
                          ? 'bg-blue-600/30 text-sky-300'
                          : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                      }`
                    }
                  >
                    {getCategoryIcon(cat.nombre)} {cat.nombre}
                  </NavLink>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        <RequireRole roles={['ADMINISTRADOR']}>
          <div className="px-3 pb-1 pt-4 text-[10px] font-bold uppercase tracking-widest text-slate-500">
            Administración
          </div>
          <NavLink to="/usuarios" onClick={closeMobile} className={navLinkClass}>
            <Users size={18} /> Usuarios y Roles
          </NavLink>
          <NavLink to="/configuracion" onClick={closeMobile} className={navLinkClass}>
            <Settings size={18} /> Configuración
          </NavLink>
        </RequireRole>
      </nav>

      {/* Pie del sidebar */}
      <div className="border-t border-slate-800 p-3.5">
        <div className="flex items-center justify-between rounded-xl bg-slate-800/70 px-3 py-2.5">
          <div className="min-w-0">
            <p className="truncate text-xs font-bold text-white">{user?.nombre || 'Usuario'}</p>
            <p className="truncate text-[10px] font-semibold uppercase tracking-wider text-sky-400">{roleName}</p>
          </div>
          <button
            type="button"
            onClick={logout}
            className="rounded-lg p-1.5 text-slate-400 transition-colors hover:bg-red-500/20 hover:text-red-400"
            title="Cerrar sesión"
          >
            <LogOut size={17} />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen bg-[#F1F5F9] font-sans text-slate-800">
      {/* Sidebar Desktop */}
      <aside className="z-20 hidden w-64 shrink-0 shadow-xl lg:block">{sidebarContent}</aside>

      {/* Sidebar Mobile Drawer */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs"
              onClick={closeMobile}
            />
            <motion.aside
              initial={{ x: -270 }}
              animate={{ x: 0 }}
              exit={{ x: -270 }}
              transition={{ type: 'spring', damping: 28, stiffness: 300 }}
              className="relative z-10 w-64 shadow-2xl"
            >
              {sidebarContent}
            </motion.aside>
          </div>
        )}
      </AnimatePresence>

      {/* Área Principal */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Header Corporativo */}
        <header className="relative z-30 flex h-18 items-center justify-between gap-4 border-b border-slate-200/80 bg-white/95 px-4 shadow-2xs backdrop-blur-sm sm:px-6">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              className="rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Abrir menú"
            >
              <Menu size={20} />
            </button>
            <h2 className="truncate text-base font-black tracking-tight text-slate-900 sm:text-lg">
              {pageTitle}
            </h2>
          </div>

          <div className="flex items-center gap-2.5 sm:gap-3">
            {/* Buscador Global Ctrl+K */}
            <button
              type="button"
              onClick={() => setCmdOpen(true)}
              className="flex items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-500 transition-colors hover:border-blue-300 hover:bg-white hover:text-slate-700"
            >
              <Search size={15} className="text-blue-600" />
              <span className="hidden md:inline">Buscar en VENTO…</span>
              <kbd className="hidden rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[10px] font-bold text-slate-400 sm:inline">
                Ctrl+K
              </kbd>
            </button>

            {/* Widget Multi-Divisa SUNAT + Conversor */}
            <CurrencyPopover tipoCambio={tipoCambio} />

            {/* Campana de Notificaciones en Vivo */}
            <NotificationsBell rol={roleName} />

            {/* Avatar rápido */}
            <div className="hidden items-center gap-2.5 border-l border-slate-200 pl-3 sm:flex">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-sky-500 text-xs font-black text-white shadow-xs">
                {initial}
              </div>
              <button
                type="button"
                onClick={logout}
                className="rounded-lg p-2 text-slate-400 transition-colors hover:bg-red-50 hover:text-red-600"
                title="Cerrar sesión"
              >
                <LogOut size={18} />
              </button>
            </div>
          </div>
        </header>

        {/* Contenido Dinámico */}
        <main className="custom-scrollbar relative flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname + location.search}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.16 }}
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      {/* Paleta de Comandos Global */}
      <CommandPalette open={cmdOpen} onClose={() => setCmdOpen(false)} rol={roleName} />
    </div>
  );
}

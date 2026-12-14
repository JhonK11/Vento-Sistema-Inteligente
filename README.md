<div align="center">

# VENTO ERP

### Sistema Inteligente de Control de Inventario, Punto de Venta y Pronóstico de Demanda

[![CI — Vento ERP](https://github.com/JhonK11/Vento-Sistema-Inteligente/actions/workflows/ci.yml/badge.svg)](https://github.com/JhonK11/Vento-Sistema-Inteligente/actions/workflows/ci.yml)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React_19-61DAFB?style=flat&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat&logo=typescript&logoColor=white)
![Tailwind CSS v4](https://img.shields.io/badge/Tailwind_CSS_v4-06B6D4?style=flat&logo=tailwindcss&logoColor=white)
![MySQL 8.0](https://img.shields.io/badge/MySQL_8.0-4479A1?style=flat&logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)

Plataforma ERP cliente-servidor orientada a negocios comerciales, ferreterías e importadoras. Integra **gestión multialmacén con Kardex transaccional estricto**, **Punto de Venta (POS) con control de caja y arqueo**, **consultas SUNAT/RENIEC**, **reportes PDF/Excel** y un **motor predictivo ARIMA(1,1,1) con cálculo estocástico de Punto de Reorden (ROP)**.

</div>

---

## Arquitectura del Sistema

```mermaid
flowchart LR
    subgraph Cliente ["Clientes (Navegador · LAN / Tailscale)"]
        UI["Vento Frontend\nReact 19 · TypeScript · Tailwind v4\nZustand · TanStack Query · Recharts"]
    end

    subgraph Servidor ["PC Servidor / Docker"]
        API["Vento Backend (REST API)\nFastAPI · SQLAlchemy · JWT/BCrypt\nARIMA (Statsmodels) · ReportLab · OpenPyXL"]
        MEDIA["Almacenamiento Local\nuploads/productos/*.webp"]
        DB[("MySQL 8.0\n42 tablas · 14 vistas\n9 triggers · 9 SPs")]
    end

    EXT["APIs Externas\nSUNAT (RUC / TC) · RENIEC (DNI)"]

    UI -- "HTTPS / HTTP REST + JWT" --> API
    API -- "SQL Transaccional\nFOR UPDATE · Triggers" --> DB
    API -- "Imágenes WebP" --> MEDIA
    API -- "Consultas en vivo" --> EXT
```

---

## Módulos Principales

| Módulo | Capacidades clave |
| :--- | :--- |
| **Dashboard Ejecutivo** | KPIs en vivo (ventas del día, periodo, capital inmovilizado, stockouts, alertas ROP), tendencia diaria y clasificación **ABC** (`v_clasificacion_abc_vigente`). |
| **Punto de Venta (POS) y Caja** | Apertura/cierre de turnos con arqueo exacto en céntimos, bloqueos `FOR UPDATE`, idempotencia por hash SHA-256, productos fraccionables (`KG`/`LT`) y emisión de tickets térmicos **PDF (A6)**. |
| **Inventario Multialmacén y Kardex** | Control por almacén/sucursal con trigger `trg_movinv_before_insert` que garantiza continuidad de `stock_anterior` → `stock_posterior` e impide sobreventas o saldos negativos. |
| **Catálogo Visual** | Gestión de productos, categorías, códigos de barras EAN-13, historial de precios y carga/optimización automática de imágenes a **WebP** con Pillow. |
| **Predicciones ARIMA y Abastecimiento** | Proyección de demanda con `ARIMA(1,1,1)` (`statsmodels`), Stock de Seguridad ($SS = Z \cdot \sqrt{L} \cdot \sigma_d$), Punto de Reorden ($ROP = \bar{d}\cdot L + SS$), clasificación (`AGOTADO`, `CRITICO`, `REORDEN`, `OPTIMO`, `SOBRESTOCK`) y exportación a Excel. |
| **Compras, Proveedores e Importaciones** | Órdenes de compra vía `sp_registrar_compra`, costo promedio ponderado en PEN/USD, cotización de dólar y consulta de RUC/DNI en vivo. |
| **Seguridad RBAC y Auditoría** | Autenticación JWT con `BCrypt`, control estricto por roles (`ADMINISTRADOR`, `GERENCIA`, `VENTAS`, `COMPRAS`, `ALMACEN`) y triggers de auditoría en MySQL. |

---

## Estructura del Proyecto

```text
Vento/
├── .github/workflows/ci.yml   # Integración continua (tests backend, frontend y build)
├── BD vento/
│   ├── vento_completo.sql     # Dump completo (tablas, vistas, triggers, SPs y datos)
│   └── *.sql                  # Scripts modulares del esquema MySQL 8.0
├── vento-backend/
│   ├── main.py                # Aplicación FastAPI, CORS dinámico y /api/health
│   ├── database.py            # Conexión SQLAlchemy + PyMySQL (.env)
│   ├── settings.py            # Gestión segura de clave JWT
│   ├── routers/               # 14 routers REST (46 endpoints)
│   ├── services/              # Lógica de ventas, caja, imágenes WebP y motor ARIMA
│   ├── schemas/               # Esquemas Pydantic de validación
│   └── tests/                 # 48 pruebas unitarias (unittest)
├── vento-frontend/
│   ├── src/pages/             # 16 pantallas operativas con protección RBAC
│   ├── src/components/        # Componentes POS, layout, tickets e imágenes
│   ├── src/lib/               # Cliente Axios dinámico (localhost/LAN), UUID y formato
│   └── tests/                 # 8 pruebas de integridad monetaria y POS
├── docker-compose.yml         # Orquestación MySQL 8.0 + Backend + Frontend (Nginx)
├── iniciar.bat                # Arranque rápido en Windows (modo PC Servidor)
└── start.ps1                  # Arranque PowerShell con detección de IP en red local
```

---

## Instalación y Puesta en Marcha

### Opción 1: Con Docker (1 comando)

Requiere [Docker Desktop](https://www.docker.com/products/docker-desktop/). Inicializa automáticamente MySQL 8.0 con `BD vento/vento_completo.sql`:

```bash
docker compose up -d --build
```

- **Aplicación Web:** http://localhost:5173
- **Documentación API (Swagger):** http://localhost:8000/docs

---

### Opción 2: Instalación Local (Windows / Desarrollo)

**Prerrequisitos:** MySQL 8.0, Python 3.12+, Node.js 20+.

1. **Crear e importar la base de datos MySQL:**
   ```sql
   CREATE DATABASE vento CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
   ```powershell
   mysql -u root -p vento < "BD vento\vento_completo.sql"
   ```

2. **Configurar el Backend:**
   ```powershell
   cd vento-backend
   copy .env.example .env
   # Edita .env con tu DATABASE_URL local (ej. mysql+pymysql://root:TU_CLAVE@localhost:3306/vento)
   python -m venv venv
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. **Instalar dependencias del Frontend:**
   ```powershell
   cd ..\vento-frontend
   npm install
   ```

4. **Iniciar todo el sistema:**
   Ejecuta `iniciar.bat` o `.\start.ps1` desde la raíz del proyecto.

---

### Opción 3: Modo PC Servidor (varias PCs en red local o Tailscale)

Vento detecta automáticamente la IP/host del servidor en el navegador (`axios.ts`) y permite orígenes de red local (`192.168.x.x`, `10.x.x.x`, `172.16–31.x.x`) y **Tailscale** (`100.x.x.x`):

1. En la **PC Servidor**, abre los puertos `5173` y `8000` en el Firewall de Windows (PowerShell como Administrador):
   ```powershell
   New-NetFirewallRule -DisplayName "Vento ERP (5173 y 8000)" -Direction Inbound -Protocol TCP -LocalPort 5173,8000 -Action Allow
   ```
2. Inicia con `iniciar.bat` o `start.ps1` (escucha en `0.0.0.0`).
3. En las demás PCs o celulares, solo abre el navegador en `http://<IP-DE-LA-PC-SERVIDOR>:5173` (sin instalar nada adicional).

---

## Usuarios de Demostración (Base de Datos Inicial)

| Rol | Correo electrónico | Contraseña | Acceso inicial |
| :--- | :--- | :---: | :--- |
| **ADMINISTRADOR** | `ana.torres@vento.pe` | `123456` | Dashboard completo y configuración |
| **GERENCIA** | `mariana.solis@vento.pe` | `123456` | Dashboard ejecutivo, reportes y ARIMA |
| **VENTAS (Cajero)** | `jorge.ramos@vento.pe` | `123456` | Caja, arqueo, POS y ventas |
| **COMPRAS** | `luis.delgado@vento.pe` | `123456` | Importaciones, compras y proveedores |
| **ALMACEN** | `carla.vega@vento.pe` | `123456` | Inventario, catálogo, kardex y traslados |

---

## Pruebas Automatizadas

```powershell
# Backend (48 pruebas unitarias: caja, ventas, concurrencia, RBAC, imágenes y ARIMA)
cd vento-backend
.\venv\Scripts\python.exe -m unittest discover -s tests -v

# Frontend (8 pruebas de precisión monetaria y reglas POS + compilación TypeScript)
cd ..\vento-frontend
npm test
npm run build
```

---

## Verificación de Salud

```http
GET /api/health
```

Verifica en tiempo real el estado de la API y la conexión activa contra MySQL (`SELECT 1`).

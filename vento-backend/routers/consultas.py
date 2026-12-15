import time
from datetime import date, datetime, timedelta, timezone
import requests
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from database import get_db
from routers.auth import get_current_user

router = APIRouter(
    prefix="/api/consultas",
    tags=["Consultas Externas (SUNAT / RENIEC / Divisas / Feriados / Clima)"],
    dependencies=[Depends(get_current_user)]
)

# Caches en memoria con TTL (evitan latencia y peticiones repetitivas)
_tc_cache = {"timestamp": 0, "data": None}
_divisas_cache = {"timestamp": 0, "data": None}
_feriados_cache: dict[int, dict] = {}
_clima_cache = {"timestamp": 0, "data": None}
_doc_cache: dict[str, tuple[float, dict]] = {}

WMO_DESC = {
    0: ("Despejado", "sun"),
    1: ("Mayormente despejado", "sun"),
    2: ("Parcialmente nublado", "cloud-sun"),
    3: ("Nublado", "cloud"),
    45: ("Neblina", "cloud"),
    48: ("Niebla densa", "cloud"),
    51: ("Llovizna ligera", "rain"),
    53: ("Llovizna moderada", "rain"),
    61: ("Lluvia ligera", "rain"),
    63: ("Lluvia moderada", "rain"),
    65: ("Lluvia fuerte", "rain"),
    80: ("Chubascos", "rain"),
    95: ("Tormenta eléctrica", "storm"),
}

FERIADOS_PE_FALLBACK = [
    ("01-01", "Año Nuevo"),
    ("05-01", "Día del Trabajo"),
    ("06-07", "Batalla de Arica y Día de la Bandera"),
    ("06-29", "San Pedro y San Pablo"),
    ("07-23", "Día de la Fuerza Aérea del Perú"),
    ("07-28", "Fiestas Patrias"),
    ("07-29", "Fiestas Patrias"),
    ("08-06", "Batalla de Junín"),
    ("08-30", "Santa Rosa de Lima"),
    ("10-08", "Combate de Angamos"),
    ("11-01", "Día de Todos los Santos"),
    ("12-08", "Inmaculada Concepción"),
    ("12-09", "Batalla de Ayacucho"),
    ("12-25", "Navidad"),
]

@router.get("/tipo-cambio")
def obtener_tipo_cambio_sunat():
    """
    Obtiene el tipo de cambio oficial de SUNAT en tiempo real (Compra / Venta).
    Implementa caché en memoria de 30 minutos y fallback seguro en caso de corte de internet.
    """
    global _tc_cache
    now = time.time()

    # Si hay caché válido (menos de 30 minutos = 1800s), retornarlo
    if _tc_cache["data"] and (now - _tc_cache["timestamp"] < 1800):
        return {**_tc_cache["data"], "cached": True}

    # 1. Intentar API primaria SUNAT (apis.net.pe)
    try:
        url = "https://api.apis.net.pe/v1/tipo-cambio-sunat"
        res = requests.get(url, timeout=4, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        if res.status_code == 200:
            data = res.json()
            tc_data = {
                "origen": data.get("origen", "SUNAT"),
                "moneda": "USD",
                "fecha": data.get("fecha", ""),
                "compra": float(data.get("compra", 3.75)),
                "venta": float(data.get("venta", 3.77)),
                "fuente": "SUNAT Oficial (En Línea)",
                "online": True
            }
            _tc_cache["timestamp"] = now
            _tc_cache["data"] = tc_data
            return {**tc_data, "cached": False}
    except Exception:
        pass

    # 2. Intentar API secundaria (Open Exchange Rates fallback)
    try:
        url_sec = "https://open.er-api.com/v6/latest/USD"
        res = requests.get(url_sec, timeout=4)
        if res.status_code == 200:
            data = res.json()
            rate = float(data.get("rates", {}).get("PEN", 3.75))
            tc_data = {
                "origen": "Mercado Interbancario",
                "moneda": "USD",
                "fecha": data.get("time_last_update_utc", "")[:10],
                "compra": round(rate - 0.015, 3),
                "venta": round(rate + 0.015, 3),
                "fuente": "Mercado Cambiario Internacional",
                "online": True
            }
            _tc_cache["timestamp"] = now
            _tc_cache["data"] = tc_data
            return {**tc_data, "cached": False}
    except Exception:
        pass

    # 3. Fallback Seguro Offline si no hay conexión a internet
    if _tc_cache["data"]:
        return {**_tc_cache["data"], "fuente": "Último registro guardado (Offline)", "online": False}

    return {
        "origen": "SUNAT",
        "moneda": "USD",
        "fecha": time.strftime("%Y-%m-%d"),
        "compra": 3.750,
        "venta": 3.770,
        "fuente": "Referencial Estándar (Offline)",
        "online": False,
        "cached": False
    }

@router.get("/ruc/{numero_ruc}")
def consultar_ruc_sunat(numero_ruc: str, db: Session = Depends(get_db)):
    """
    Consulta un RUC primero en la base local de clientes (instantáneo) y luego en SUNAT en línea.
    """
    numero = numero_ruc.strip()
    if len(numero) != 11 or not numero.isdigit():
        raise HTTPException(status_code=400, detail="El RUC debe tener exactamente 11 dígitos numéricos.")

    if not (numero.startswith("10") or numero.startswith("20") or numero.startswith("15") or numero.startswith("17")):
        raise HTTPException(status_code=400, detail="El RUC ingresado no posee un formato válido de SUNAT (debe iniciar con 10, 20, 15 o 17).")

    local = db.execute(
        text("""
            SELECT id_cliente, nombre_razon_social, direccion
            FROM clientes
            WHERE numero_documento = :num AND estado = 1
            LIMIT 1
        """),
        {"num": numero},
    ).mappings().first()
    if local:
        return {
            "id_cliente": int(local["id_cliente"]),
            "tipo_documento": "RUC",
            "numero_documento": numero,
            "nombre_razon_social": local["nombre_razon_social"],
            "estado": "ACTIVO",
            "condicion": "HABIDO",
            "direccion": local["direccion"],
            "fuente": "Base de datos local",
            "es_valido": True,
        }

    cached = _doc_cache.get(f"RUC:{numero}")
    if cached and (time.time() - cached[0] < 3600):
        return cached[1]

    try:
        url = f"https://api.apis.net.pe/v1/ruc?numero={numero}"
        res = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        if res.status_code == 200:
            data = res.json()
            out = {
                "tipo_documento": "RUC",
                "numero_documento": numero,
                "nombre_razon_social": data.get("nombre", "").strip(),
                "estado": data.get("estado", "ACTIVO").strip(),
                "condicion": data.get("condicion", "HABIDO").strip(),
                "direccion": data.get("direccion", "").strip() or None,
                "departamento": data.get("departamento", "").strip() or None,
                "provincia": data.get("provincia", "").strip() or None,
                "distrito": data.get("distrito", "").strip() or None,
                "fuente": "SUNAT en línea",
                "es_valido": True,
            }
            _doc_cache[f"RUC:{numero}"] = (time.time(), out)
            return out
        if res.status_code == 404:
            raise HTTPException(status_code=404, detail="El RUC no fue encontrado en SUNAT.")
        if res.status_code == 429:
            raise HTTPException(status_code=429, detail="El servicio público de SUNAT está saturado. Puedes registrar el cliente manualmente.")
        raise HTTPException(status_code=502, detail="No se pudo obtener respuesta del servicio de SUNAT.")
    except HTTPException:
        raise
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Tiempo de espera agotado al consultar SUNAT. Puedes registrarlo manualmente.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en consulta de RUC: {str(e)}")


@router.get("/dni/{numero_dni}")
def consultar_dni_reniec(numero_dni: str, db: Session = Depends(get_db)):
    """
    Consulta un DNI primero en la base local de clientes (instantáneo) y luego en RENIEC en línea.
    """
    numero = numero_dni.strip()
    if len(numero) != 8 or not numero.isdigit():
        raise HTTPException(status_code=400, detail="El DNI debe tener exactamente 8 dígitos numéricos.")

    local = db.execute(
        text("""
            SELECT id_cliente, nombre_razon_social, direccion
            FROM clientes
            WHERE numero_documento = :num AND estado = 1
            LIMIT 1
        """),
        {"num": numero},
    ).mappings().first()
    if local:
        return {
            "id_cliente": int(local["id_cliente"]),
            "tipo_documento": "DNI",
            "numero_documento": numero,
            "nombre_razon_social": local["nombre_razon_social"],
            "direccion": local["direccion"],
            "fuente": "Base de datos local",
            "es_valido": True,
        }

    cached = _doc_cache.get(f"DNI:{numero}")
    if cached and (time.time() - cached[0] < 3600):
        return cached[1]

    try:
        url = f"https://api.apis.net.pe/v1/dni?numero={numero}"
        res = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        if res.status_code == 200:
            data = res.json()
            nombres = data.get("nombres", "").strip()
            ape_pat = data.get("apellidoPaterno", "").strip()
            ape_mat = data.get("apellidoMaterno", "").strip()
            nombre_completo = data.get("nombre", "").strip()

            if not nombre_completo and (nombres or ape_pat):
                nombre_completo = f"{nombres} {ape_pat} {ape_mat}".strip()

            out = {
                "tipo_documento": "DNI",
                "numero_documento": numero,
                "nombre_razon_social": nombre_completo,
                "nombres": nombres,
                "apellido_paterno": ape_pat,
                "apellido_materno": ape_mat,
                "fuente": "RENIEC en línea",
                "es_valido": True,
            }
            _doc_cache[f"DNI:{numero}"] = (time.time(), out)
            return out
        if res.status_code == 404:
            raise HTTPException(status_code=404, detail="El DNI no fue encontrado en RENIEC.")
        if res.status_code == 429:
            raise HTTPException(status_code=429, detail="El servicio público de RENIEC está saturado. Puedes registrar el cliente manualmente.")
        raise HTTPException(status_code=502, detail="No se pudo obtener respuesta del servicio de RENIEC.")
    except HTTPException:
        raise
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Tiempo de espera agotado al consultar RENIEC. Puedes registrarlo manualmente.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en consulta de DNI: {str(e)}")

@router.post("/clientes/guardar-o-buscar")
def guardar_o_buscar_cliente_rapido(
    tipo_documento: str = Query(..., pattern="^(DNI|RUC|CE|PASAPORTE)$"),
    numero_documento: str = Query(...),
    nombre_razon_social: str = Query(...),
    direccion: Optional[str] = Query(None),
    telefono: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Busca si el cliente ya existe por su documento. Si no existe, lo inserta en la base de datos 
    y devuelve su id_cliente para asignarlo inmediatamente a la venta en el POS.
    """
    num = numero_documento.strip()
    nom = nombre_razon_social.strip()

    # Buscar existente
    existente = db.execute(
        text("SELECT id_cliente, nombre_razon_social, numero_documento FROM clientes WHERE tipo_documento = :td AND numero_documento = :nd"),
        {"td": tipo_documento, "nd": num}
    ).mappings().first()

    if existente:
        return {
            "status": "success",
            "message": "Cliente ya registrado",
            "id_cliente": existente["id_cliente"],
            "nombre_razon_social": existente["nombre_razon_social"],
            "nuevo": False
        }

    # Insertar nuevo cliente
    insert_query = text("""
        INSERT INTO clientes (tipo_documento, numero_documento, nombre_razon_social, direccion, telefono, email, estado)
        VALUES (:td, :nd, :nom, :dir, :tel, :em, 1)
    """)
    db.execute(insert_query, {
        "td": tipo_documento,
        "nd": num,
        "nom": nom,
        "dir": direccion,
        "tel": telefono,
        "em": email
    })
    db.commit()

    nuevo = db.execute(
        text("SELECT id_cliente, nombre_razon_social FROM clientes WHERE tipo_documento = :td AND numero_documento = :nd"),
        {"td": tipo_documento, "nd": num}
    ).mappings().first()

    return {
        "status": "success",
        "message": "Cliente registrado exitosamente",
        "id_cliente": nuevo["id_cliente"],
        "nombre_razon_social": nuevo["nombre_razon_social"],
        "nuevo": True
    }


@router.get("/divisas")
def obtener_divisas_internacionales():
    """
    Tasas de cambio multi-divisa (PEN frente a USD, EUR, CNY, CLP, BRL) vía Open Exchange Rates.
    Útil para importaciones desde China/EE.UU./Europa y cotizaciones rápidas.
    """
    now = time.time()
    if _divisas_cache["data"] and (now - _divisas_cache["timestamp"] < 1800):
        return {**_divisas_cache["data"], "cached": True}

    monedas = [
        ("USD", "Dólar Estadounidense", "$"),
        ("EUR", "Euro", "€"),
        ("CNY", "Yuan Chino (RMB)", "¥"),
        ("CLP", "Peso Chileno", "CLP$"),
        ("BRL", "Real Brasileño", "R$"),
    ]
    try:
        res = requests.get("https://open.er-api.com/v6/latest/PEN", timeout=5)
        if res.status_code == 200:
            payload = res.json()
            rates = payload.get("rates") or {}
            items = []
            for code, nombre, simbolo in monedas:
                por_pen = float(rates.get(code, 0))
                pen_por_unidad = round(1.0 / por_pen, 4) if por_pen > 0 else 0.0
                items.append({
                    "codigo": code,
                    "nombre": nombre,
                    "simbolo": simbolo,
                    "pen_por_unidad": pen_por_unidad,
                    "unidades_por_pen": round(por_pen, 4),
                })
            data = {
                "base": "PEN",
                "actualizado": str(payload.get("time_last_update_utc", ""))[:16],
                "fuente": "ExchangeRate-API (En Línea)",
                "online": True,
                "divisas": items,
            }
            _divisas_cache["timestamp"] = now
            _divisas_cache["data"] = data
            return {**data, "cached": False}
    except Exception:
        pass

    fallback = {
        "base": "PEN",
        "actualizado": time.strftime("%Y-%m-%d"),
        "fuente": "Referencial Offline",
        "online": False,
        "divisas": [
            {"codigo": "USD", "nombre": "Dólar Estadounidense", "simbolo": "$", "pen_por_unidad": 3.76, "unidades_por_pen": 0.266},
            {"codigo": "EUR", "nombre": "Euro", "simbolo": "€", "pen_por_unidad": 4.05, "unidades_por_pen": 0.247},
            {"codigo": "CNY", "nombre": "Yuan Chino (RMB)", "simbolo": "¥", "pen_por_unidad": 0.52, "unidades_por_pen": 1.923},
            {"codigo": "CLP", "nombre": "Peso Chileno", "simbolo": "CLP$", "pen_por_unidad": 0.004, "unidades_por_pen": 250.0},
            {"codigo": "BRL", "nombre": "Real Brasileño", "simbolo": "R$", "pen_por_unidad": 0.65, "unidades_por_pen": 1.538},
        ],
    }
    return {**fallback, "cached": False}


@router.get("/feriados")
def obtener_feriados_peru(anio: Optional[int] = Query(None, ge=2020, le=2035)):
    """
    Calendario oficial de feriados nacionales del Perú (Nager.Date API) + próximo feriado
    para planificación de campañas comerciales, stock y turnos de caja.
    """
    hoy = datetime.now(timezone(timedelta(hours=-5))).date()
    year = anio or hoy.year
    now = time.time()

    cached = _feriados_cache.get(year)
    if cached and (now - cached["timestamp"] < 86400):
        feriados = cached["items"]
        online = cached["online"]
    else:
        feriados = None
        online = False
        try:
            r = requests.get(f"https://date.nager.at/api/v3/PublicHolidays/{year}/PE", timeout=5)
            if r.status_code == 200:
                feriados = [
                    {"fecha": item["date"], "nombre": item.get("localName") or item.get("name")}
                    for item in r.json()
                ]
                online = True
        except Exception:
            pass
        if not feriados:
            feriados = [{"fecha": f"{year}-{mmdd}", "nombre": nom} for mmdd, nom in FERIADOS_PE_FALLBACK]
        _feriados_cache[year] = {"timestamp": now, "items": feriados, "online": online}

    proximos = []
    for f in feriados:
        try:
            fd = date.fromisoformat(f["fecha"])
            delta = (fd - hoy).days
            if delta >= 0:
                proximos.append({**f, "dias_restantes": delta})
        except ValueError:
            continue

    return {
        "pais": "PE",
        "anio": year,
        "online": online,
        "proximo_feriado": proximos[0] if proximos else None,
        "proximos": proximos[:4],
        "feriados": feriados,
    }


@router.get("/clima-sedes")
def obtener_clima_sedes():
    """
    Condiciones climáticas en tiempo real de las sedes operativas (Lima/Callao y Puno)
    vía Open-Meteo API para soporte logístico de despachos.
    """
    now = time.time()
    if _clima_cache["data"] and (now - _clima_cache["timestamp"] < 1800):
        return {**_clima_cache["data"], "cached": True}

    sedes_meta = [
        {"nombre": "Callao / Lima", "lat": -12.05, "lon": -77.04},
        {"nombre": "Puno Centro", "lat": -15.84, "lon": -70.02},
    ]
    try:
        lats = ",".join(str(s["lat"]) for s in sedes_meta)
        lons = ",".join(str(s["lon"]) for s in sedes_meta)
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lats}&longitude={lons}"
            "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=America/Lima"
        )
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            raw = r.json()
            lista = raw if isinstance(raw, list) else [raw]
            sedes = []
            for meta, item in zip(sedes_meta, lista):
                cur = item.get("current") or {}
                wcode = int(cur.get("weather_code", 0))
                desc, icono = WMO_DESC.get(wcode, ("Condición variable", "cloud-sun"))
                sedes.append({
                    "sede": meta["nombre"],
                    "temperatura_c": round(float(cur.get("temperature_2m", 0)), 1),
                    "humedad_pct": int(cur.get("relative_humidity_2m", 0)),
                    "viento_kmh": round(float(cur.get("wind_speed_10m", 0)), 1),
                    "condicion": desc,
                    "icono": icono,
                })
            data = {"fuente": "Open-Meteo (En Línea)", "online": True, "sedes": sedes}
            _clima_cache["timestamp"] = now
            _clima_cache["data"] = data
            return {**data, "cached": False}
    except Exception:
        pass

    return {
        "fuente": "Sin conexión",
        "online": False,
        "cached": False,
        "sedes": [
            {"sede": "Callao / Lima", "temperatura_c": 21.0, "humedad_pct": 76, "viento_kmh": 12.0, "condicion": "Parcialmente nublado", "icono": "cloud-sun"},
            {"sede": "Puno Centro", "temperatura_c": 12.0, "humedad_pct": 52, "viento_kmh": 10.0, "condicion": "Despejado", "icono": "sun"},
        ],
    }

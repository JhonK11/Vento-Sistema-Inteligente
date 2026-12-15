# Análisis técnico de Vento

Fecha de revisión: 16 de octubre de 2026.

Este documento conserva el diagnóstico inicial. Parte de los hallazgos se corrigió después; consultar [IMPLEMENTACION_CONFIABILIDAD.md](IMPLEMENTACION_CONFIABILIDAD.md) para el alcance y las verificaciones de los cambios.

## Alcance y resultado

Se revisaron la estructura, documentación, código propio de backend y frontend, esquemas SQL, scripts auxiliares, configuración de ejecución y Docker. También se consultó la base MySQL local para verificar estructura, procedimientos y triggers. Las consultas a MySQL fueron de lectura; no se ejecutaron procedimientos de escritura ni se registraron ventas o compras.

Vento tiene una implementación amplia de inventario, POS, compras, proveedores, usuarios, reportes y predicción de demanda. El frontend compila y la API carga con la base actual. Los principales problemas están en autorización, fidelidad de métricas y reproducibilidad de la instalación. Requiere correcciones antes de utilizarse para operaciones comerciales reales.

## Arquitectura encontrada

- Frontend: React 19, TypeScript, Vite, Tailwind CSS 4, React Router, Zustand, TanStack Query/Table y Recharts.
- Backend: FastAPI, Pydantic, SQLAlchemy con consultas SQL nativas, PyMySQL, bcrypt y PyJWT.
- Analítica: NumPy, pandas y statsmodels para ARIMA.
- Exportaciones: openpyxl y ReportLab.
- Persistencia: MySQL, con reglas de negocio distribuidas entre API, procedimientos almacenados y triggers.
- Infraestructura: Docker Compose con MySQL, API y Nginx; script local PowerShell.

La separación por routers y páginas facilita localizar funciones. El uso de parámetros SQL y validaciones positivas de cantidades constituye una buena base. El trigger de stock instalado utiliza `FOR UPDATE` y bloquea saldos físicos negativos. Usuarios, configuración, reportes y creación de compras sí tienen restricciones de rol en backend.

## Verificaciones realizadas

| Comprobación | Resultado |
| --- | --- |
| Frontend: `npm.cmd run build` | Correcto, TypeScript y Vite completan el build. |
| Frontend: `npm.cmd run lint` | Falla: 23 errores y 1 advertencia. |
| Tamaño del JavaScript principal | 1.098,56 kB minificado; 317,65 kB gzip. Vite advierte del tamaño. |
| Backend: importación de `main` y generación de OpenAPI | Correcto; 34 rutas distintas en OpenAPI. |
| Backend: `pip check` | Sin dependencias rotas en el entorno local instalado. |
| Análisis sintáctico de Python propio | 32 archivos válidos; `fix_imports.py` tiene un error de sintaxis. |
| Conexión local a MySQL | Correcta. |
| Funciones de lectura del backend | 19 funciones ejecutadas directamente sin excepciones, incluyendo generación de Excel y PDF de inventario. |
| Pronóstico individual del producto 1 | Ejecuta ARIMA(1,1,1), pero entrega fechas de proyección ya pasadas. |
| Pruebas automáticas del proyecto | No se encontraron pruebas propias ni configuración de CI. |

Las llamadas directas a funciones no verifican el recorrido HTTP, las dependencias de autorización ni la serialización de respuestas. No se hicieron pruebas visuales de navegador, de carga, de escritura transaccional, de instalación limpia de Docker o de disponibilidad de proveedores externos. El build regeneró los artefactos de `dist`; no se modificó código de aplicación.

## Hallazgos prioritarios

### 1. Autorización por roles incompleta — alta

Archivos: `vento-backend/routers/productos.py`, `proveedores.py`, `ventas.py`, `dashboard.py`, `predicciones.py`, `catalogos.py` y `movimientos.py`.

Estos routers exigen autenticación, pero varias operaciones no verifican el rol. Por ejemplo, un usuario de ventas autenticado puede invocar directamente cambios de precio, bajas de productos o modificaciones de proveedores, aunque los menús y rutas del frontend oculten esas funciones. Los indicadores gerenciales también son accesibles mediante API a cualquier usuario autenticado.

Acción: definir una matriz de permisos por operación y aplicarla en el servidor. Añadir pruebas HTTP que comprueben 401/403 y acceso permitido para cada rol.

### 2. Secretos incluidos en el código — alta

Archivos: `vento-backend/database.py:12`, `vento-backend/routers/auth.py:23`, `docker-compose.yml` y varios scripts auxiliares.

Hay una credencial de MySQL escrita en código y una clave JWT fija como valor por defecto, además de credenciales de desarrollo en Compose. Si se usa esa clave JWT conocida, la firma deja de proteger la identidad y el rol declarados en el token.

Acción: rotar los secretos incluidos, exigir variables de entorno y usar un usuario MySQL con permisos limitados. No publicar estos valores junto al código.

### 3. Las sesiones no reflejan bajas o cambios de rol — alta

Archivo: `vento-backend/routers/auth.py:36`.

`get_current_user` valida la firma y expiración y devuelve el payload sin consultar el estado del usuario en MySQL. Desactivar una cuenta, cambiar su contraseña o quitarle un rol no invalida sus tokens existentes. El plazo por defecto de expiración es de 1.440 minutos.

Acción: comprobar el usuario y sus permisos vigentes, o implementar una versión de sesión/revocación con una política explícita de expiración.

### 4. Creación de productos incompatible con el esquema actual — alta

Archivos: `vento-backend/routers/productos.py:112`, `vento-backend/schemas/productos.py` y `vento_productos.sql:34`.

El INSERT omite `id_unidad`. Se confirmó en MySQL que este campo es obligatorio y carece de valor por defecto. Además, la API permite una categoría nula aunque `id_categoria` también es obligatorio. El flujo de creación del catálogo puede fallar por estas diferencias.

El producto y su precio inicial se guardan con dos commits: si falla el precio, puede quedar un producto creado parcialmente.

Acción: incluir unidad de medida, exigir categoría válida y guardar producto/precio en una sola transacción.

### 5. Las ventas registran costo cero desde el POS — alta

Archivos: `vento-frontend/src/pages/NuevaVenta.tsx:61`, `:94` y `vento-backend/routers/ventas.py`.

El POS envía siempre `costo_unitario: 0`. El procedimiento `sp_registrar_venta` instalado acepta ese costo del JSON y lo guarda en el detalle y el movimiento. Las vistas de utilidad usan ese costo, por lo que estas ventas sobreestiman el margen bruto. También se aceptan precios suministrados por el cliente sin una política de autorización de cambios de precio.

Acción: resolver el costo en el servidor con la política de valorización definida y controlar las excepciones de precio por rol. La API debe devolver los importes definitivos para el comprobante.

### 6. El resumen de abastecimiento multiplica ventas — alta

Archivo: `vento-backend/routers/predicciones.py:340`.

El total de ventas ya está agregado por producto en una subconsulta. Al unirlo con las filas de inventario por almacén y volver a sumarlo, se cuenta una vez por almacén.

Comprobación con datos locales:

| Producto | Filas de almacén | Ventas reales en la ventana consultada | Ventas usadas por el resumen |
| --- | ---: | ---: | ---: |
| 1 | 2 | 4 | 8 |
| 2 | 2 | 20 | 40 |
| 5 | 2 | 40 | 80 |

Acción: agregar inventario y ventas por separado antes de unirlos. Verificar la misma propiedad ante múltiples proveedores principales. El error afecta demanda, ROP, cantidades y presupuesto sugerido.

### 7. El historial insuficiente genera falsas ventas reales — alta

Archivo: `vento-backend/routers/predicciones.py:120`.

Con menos de dos días de ventas se inventan siete observaciones y se devuelven bajo `ventas_reales`. También se impone demanda mínima y se sustituye un costo desconocido o cero por S/ 10. Esto convierte supuestos en aparentes observaciones y presupuestos.

Acción: conservar el historial real y señalar explícitamente la insuficiencia de datos. Las estimaciones deben distinguirse de las observaciones y los costos desconocidos deben permanecer identificados como tales.

### 8. El horizonte ARIMA puede estar en el pasado — alta

Archivo: `vento-backend/routers/predicciones.py:213`.

La serie termina en la última venta y el pronóstico comienza al día siguiente de esa venta. Los días sin ventas posteriores no se incorporan hasta la fecha de análisis. En la ejecución del producto 1, el horizonte de 14 días fue del 26 de septiembre al 9 de octubre de 2026, anterior a esta revisión del 16 de octubre.

Acción: construir la serie hasta la fecha de corte actual y distinguir días sin ventas de períodos sin observación o sin disponibilidad.

### 9. Instalación de base de datos incompleta e inconsistente — alta

Archivos: `docker-compose.yml`, `vento_routines.sql`, `03_fase3_costeo.sql`, `vento-backend/update_sp.py` y `update_sp2.py`.

Compose crea una base vacía y no importa tablas, vistas, procedimientos ni triggers. `vento_routines.sql` contiene vistas, pero no exporta los procedimientos y triggers existentes en MySQL. El funcionamiento local depende de objetos no reproducidos por ese archivo.

La migración `03_fase3_costeo.sql` agrega una columna ya presente en el dump, define una firma de compra distinta a la que invoca el router y referencia columnas de movimientos que no coinciden con el esquema exportado. Hay versiones adicionales del procedimiento dentro de scripts Python.

Acción: crear una fuente única y versionada de migraciones, con inicialización documentada y verificación de instalación desde una base vacía. Agregar healthcheck de MySQL y espera de disponibilidad; `depends_on` por sí solo expresa orden de arranque.

### 10. Costeo de compras expuesto a concurrencia — media/alta

Fuente: definición instalada de `sp_registrar_compra`, también presente en `update_sp2.py`.

Se leen el stock total y el costo promedio antes de bloquear explícitamente la fila del producto para el cálculo. Dos compras simultáneas pueden calcular promedios con el mismo estado anterior y sobrescribirse. El bloqueo de inventario en el trigger protege el stock físico, pero ocurre después del cálculo del costo.

Acción: serializar el cálculo por producto con un orden de bloqueos consistente y probar compras concurrentes. No se ejecutó una reproducción concurrente con escrituras durante esta revisión.

## Observaciones por módulo

- **Inventario y kardex:** el bloqueo de stock físico es una fortaleza. El trigger inspeccionado no descuenta reservas al decidir si una salida es admisible; conviene definir si el POS puede consumir stock reservado. El listado global de movimientos se corta en 100 registros sin paginación.
- **Lotes:** ventas fuerza `id_lote=None` y el formulario de compra no recoge lotes. El catálogo contiene productos con seguimiento por lote y vencimiento. Revisar asignación de lotes y política FIFO/FEFO antes de considerar completa la trazabilidad.
- **Compras/importaciones:** la página registra compras recibidas mediante `/compras`. El ciclo de importación, contenedores, aduanas y distribución de costos tiene tablas/procedimientos, pero no un flujo completo expuesto por los routers revisados. El promedio de compra no incorpora por sí solo fletes, seguros y aduanas.
- **Cabecera de compras:** el procedimiento instalado usa descuento e impuesto para calcular el total, pero no los inserta en sus columnas de cabecera. La interfaz actual envía cero; otros clientes de la API pueden introducir diferencias entre componentes y total.
- **POS:** faltan estado de envío y bloqueo durante el cobro. Números de venta aleatorios entre 0 y 99.999 pueden colisionar. El monto pagado solo calcula vuelto; no se valida ni se persiste como cobro. El lector busca SKU y no el campo `codigo_barras` del esquema.
- **Impuestos y configuración:** la venta llama al procedimiento con impuesto cero, mientras el ticket muestra una etiqueta fija de IGV. La configuración de empresa e impuestos no se consume de forma general en los flujos revisados; el ticket tiene datos empresariales escritos directamente en código.
- **Predicciones y ROP:** hay políticas distintas en el dashboard, en el ARIMA individual y en el resumen global. Las predicciones suman almacenes y comparan stock físico, aunque consultan también stock disponible. No descuentan pedidos/reservas de manera integral. No se encontró evaluación temporal del modelo con métricas de error. La fórmula de cantidad sugerida usa días de cobertura fijos; no es un EOQ calculado con costos de ordenar y mantener inventario.
- **Reportes:** se generaron Excel y PDF de inventario sin excepción con los datos actuales. El PDF muestra filas por almacén sin identificar el almacén. El Excel carga todos los movimientos en memoria y no permite filtrar período. Los textos escritos directamente como celdas pueden interpretarse como fórmulas si comienzan por `=`; forzar texto en campos editables. En los PDF, escapar texto dinámico que se pasa a `Paragraph` y limitar anchos de contenido.
- **Autenticación frontend:** el token se persiste en almacenamiento local. El `QueryClient` vive fuera de `App` y no se limpia al cerrar sesión; pueden permanecer datos de la sesión anterior en caché. Definir una limpieza de caché y cancelación de consultas al cambiar de usuario.
- **Navegación:** COMPRAS y ALMACEN tienen `/` como ruta por defecto, pero esa ruta solo admite ADMINISTRADOR y GERENCIA. Pueden entrar inicialmente en una pantalla de acceso denegado.
- **Caché:** las categorías del sidebar usan una clave distinta de la que se invalida al crear una categoría; pueden quedar desactualizadas. Compras y ventas tampoco invalidan sistemáticamente stock, indicadores y predicciones.
- **Errores:** varias páginas interpretan un error de consulta como lista vacía. El manejador general y algunos routers devuelven `str(exc)` al usuario, pudiendo revelar SQL y detalles internos.
- **Validación y dinero:** hay uso de `float` para dinero; compras comienza con Decimal, pero lo convierte a float antes del JSON. Faltan límites y enumeraciones en varios campos, así como política de longitud de contraseña compatible con bcrypt.
- **Interfaz:** el layout conserva un sidebar de ancho fijo sin navegación móvil específica. Algunos textos presentan problemas de codificación. No se hizo una revisión visual ni de accesibilidad en navegador.
- **Mantenimiento:** `fix_imports.py` es sintácticamente inválido; otros scripts de parche ejecutan cambios al invocarse y contienen credenciales. Conviene sustituirlos por migraciones o herramientas administrativas delimitadas.
- **Empaquetado:** faltan `.dockerignore`; los `COPY . .` pueden incluir `venv`, dependencias locales y archivos de entorno. Frontend usa `npm install` en Docker y varias dependencias Python no tienen versión fijada.
- **Documentación:** README menciona React 18 aunque el paquete usa React 19. PROJECT_STATUS contiene observaciones ya resueltas, como ausencia de requirements o valorización del dashboard con precio de venta; el código actual usa `costo_promedio_pen`.
- **Control de versiones:** la carpeta raíz no es un repositorio Git según `git status`; no se encontraron workflows de CI ni pruebas propias.

## Secuencia de corrección recomendada

1. Rotar secretos, cerrar permisos de API y resolver revocación de sesiones.
2. Corregir el alta transaccional de productos y el costo de ventas calculado por servidor.
3. Corregir agregación, fechas y observaciones sintéticas en predicciones.
4. Consolidar migraciones con todos los objetos de MySQL y validar instalación limpia.
5. Probar atomicidad, stock insuficiente, reservas y concurrencia de compras/ventas en una base de prueba.
6. Unificar ROP, lotes, impuestos, configuración e importaciones según las reglas acordadas del negocio.
7. Limpiar ESLint, completar tipado, paginar consultas y dividir el bundle por rutas.
8. Añadir pruebas HTTP por roles y flujos esenciales, junto con build/lint y verificación de migraciones en CI.

Las primeras pruebas deben cubrir decisiones de negocio y fallos que alteran inventario, permisos o importes. El build correcto acredita que el frontend se empaqueta, pero no valida la exactitud operativa de esos procesos.

# Implementación: abastecimiento y confiabilidad

Estado registrado: 17 de octubre de 2026.

Para la actualización de apertura/cierre de caja, historial y costo de ventas tomado por el servidor, consultar [IMPLEMENTACION_CAJA_VENTAS.md](IMPLEMENTACION_CAJA_VENTAS.md).

Las fotografías y la actualización posterior del punto de venta se documentan en [IMPLEMENTACION_IMAGENES_CAJA.md](IMPLEMENTACION_IMAGENES_CAJA.md). Esa actualización incluye una migración aditiva para `productos.imagen_url`.

## Funciones disponibles

### Plan de compras sugeridas

En **Pronóstico ARIMA → Plan de Compras Sugeridas** se consulta el stock disponible, descontando reservas, junto con ventas emitidas de hasta 30 días completos. El corte usa hora de Perú y excluye el día en curso para no tratar un día parcial como completo.

El cálculo agrega ventas e inventario por separado y elige un proveedor principal de forma determinista. No duplica ventas por cantidad de almacenes o proveedores. Los productos sin ventas no generan compras automáticas. Un costo faltante aparece como **Costo por confirmar** y queda excluido del presupuesto conocido; la interfaz indica cuando el presupuesto es parcial.

El botón **Exportar plan a Excel** descarga cantidades, ROP, seguridad, proveedores, prioridad e inversión. La hoja incluye fecha de corte, cobertura y cantidad de propuestas sin costo. SKU y nombres se escriben como texto para evitar que Excel los interprete como fórmulas.

Usuarios ADMINISTRADOR y COMPRAS pueden usar **Preparar compra / Ordenar** para abrir Importaciones con producto, cantidad y proveedor precargados. Los costos estimados se precargan en PEN; el operador debe confirmar moneda, precio y almacén antes del registro. No se registra ninguna compra al pulsar estos enlaces.

### Pronóstico individual

- Serie diaria desde el alta del producto hasta el corte actual, limitada a 365 días.
- Conserva las ventas registradas e incorpora días sin ventas; no fabrica ventas históricas.
- Con historial limitado usa la media diaria observada; ARIMA se intenta con al menos 28 días y 7 días con ventas.
- Identifica historial sin ventas, limitado o disponible para modelado. Esta clasificación no representa una medición de precisión predictiva.
- La proyección empieza después del corte, sin reutilizar fechas posteriores a la última venta que ya quedaron en el pasado.
- Gráfica con banda de intervalo y tratamiento de cobertura no estimable y costos desconocidos.
- Política de reposición reutilizable con 20 días adicionales de cobertura y factor normal calculado para el nivel de servicio elegido.

El resumen global usa la media observada y el análisis individual puede usar ARIMA. Ambos reutilizan la misma política de reposición, aunque su estimación de demanda puede diferir. Las ventas observadas no corrigen demanda perdida por stockouts ni incluyen pedidos en tránsito.

### Permisos y sesión

- Las operaciones de escritura de productos y categorías requieren ADMINISTRADOR o ALMACEN.
- Las escrituras de proveedores y compras requieren ADMINISTRADOR o COMPRAS.
- Ventas y tickets requieren ADMINISTRADOR o VENTAS.
- Dashboard requiere ADMINISTRADOR o GERENCIA.
- Movimientos y kardex por producto requieren ADMINISTRADOR, GERENCIA o ALMACEN.
- Predicciones y exportación del plan admiten ADMINISTRADOR, GERENCIA, ALMACEN y COMPRAS.
- Usuarios y configuración conservan su restricción de administrador; reportes generales conservan su restricción de administrador/gerencia.

La API verifica el usuario y rol vigentes en MySQL en cada petición. Desactivar usuario/rol elimina su acceso aunque conserve un JWT anterior. El rol declarado dentro del JWT no determina permisos. `/api/auth/me` sincroniza la identidad vigente al abrir la aplicación. El cambio de contraseña por sí solo todavía no revoca todos los tokens emitidos.

La caché de consultas se limpia al cerrar sesión o cambiar token/rol. Una respuesta 401 de una sesión anterior no cierra una sesión nueva. COMPRAS y ALMACEN ahora tienen una página inicial accesible para su rol.

### Alta de productos y mantenimiento del frontend

El catálogo permite elegir categoría y unidad de medida obligatorias. Producto y precio inicial se insertan con un único commit, con rollback si falla cualquier parte. Se añadió `/api/unidades-medida`.

Se corrigieron los 23 errores previos de ESLint: tipado de formularios, errores HTTP, gráficos y comprobantes; estado derivado de categorías y configuración; e inicialización de números de venta. El número de venta usa un identificador aleatorio de 96 bits en lugar del rango anterior de 100.000 valores; la asignación secuencial centralizada sigue siendo una mejora futura.

Las páginas se cargan bajo demanda. En la compilación verificada, el archivo JavaScript principal pasó de 1.098,56 kB a aproximadamente 419,52 kB minificados. Otros módulos y bibliotecas se descargan cuando hacen falta; esta cifra no es el tamaño total de la aplicación ni una medición de tiempo de carga.

## Clave JWT y arranque

Se eliminó la clave JWT pública como valor por defecto. Al iniciar sin `SECRET_KEY`, se genera una clave privada en `vento-backend/.jwt-secret`, que queda excluida de Git y Docker. No copiarla a la documentación ni publicarla. Suprimir o cambiar esa clave invalida sesiones existentes.

En despliegues con varias réplicas o recreación de contenedores, configurar una `SECRET_KEY` privada estable de al menos 32 caracteres mediante variables de entorno. La clave pública anterior se rechaza al iniciar. Los archivos `.env.example` y Compose ya no incluyen esa clave.

Después de reiniciar el backend con estos cambios, los usuarios deben volver a iniciar sesión. No se migraron tablas ni se ejecutaron procedimientos de escritura en la base comercial.

## Validación

Desde `vento-backend`:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

17 pruebas pasan. Usan SQLite en memoria y un cliente ASGI local; no requieren httpx, pytest ni conexión de escritura a MySQL. Cubren rechazo de roles, cuentas desactivadas, roles actualizados, expiración, tokens incompletos, alta atómica de productos, rollback al fallar el precio, agregación con múltiples almacenes/proveedores, exclusión de ventas anuladas, fechas de proyección, ausencia de demanda, costos desconocidos y exportación Excel.

Desde `vento-frontend`:

```powershell
npm.cmd run build
npm.cmd run lint
```

Build correcto. ESLint termina sin errores y conserva una advertencia de compatibilidad de TanStack Table con React Compiler. También se consultaron los endpoints predictivos directamente contra MySQL local, solo en lectura.

No se ejecutaron ventas o compras reales, ni pruebas visuales de navegador, concurrencia de MySQL o despliegue completo con Docker.

## Pendientes que conserva el diagnóstico inicial

Esta implementación no resuelve todavía el costo de ventas recibido desde el cliente, los secretos de conexión MySQL existentes en scripts auxiliares, la consolidación de migraciones/triggers, el costeo concurrente de compras, trazabilidad completa de lotes, impuestos o tratamiento general de errores internos. Consultar el análisis inicial para su contexto. La base comercial permanece sin modificaciones de datos ni esquema.

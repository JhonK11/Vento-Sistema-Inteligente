# Caja por turno e historial de ventas

Actualizado el 18 de octubre de 2026.

## Flujo de uso

1. Iniciar sesión como VENTAS o ADMINISTRADOR y abrir **Ventas → Caja y arqueo**.
2. Elegir almacén e indicar el fondo inicial de efectivo. Cada usuario puede tener un turno abierto.
3. Ir a **Nueva venta**. El almacén queda fijado al de la caja abierta. Todas las ventas nuevas, de cualquier método, necesitan ese turno.
4. Registrar las ventas. En efectivo se exige importe recibido suficiente y se guarda el vuelto.
5. Registrar cualquier ingreso o retiro manual con un motivo. Los retiros no pueden superar el efectivo esperado.
6. Al terminar, volver a **Caja y arqueo**, introducir el efectivo contado y guardar el cierre. Si existe diferencia, debe explicarse.

El cierre conserva efectivo esperado, conteo real, faltante/sobrante, fecha y usuario responsable. El turno cerrado deja de admitir ventas y movimientos nuevos. Se puede abrir otro turno después.

El efectivo esperado se calcula como:

`fondo inicial + ventas emitidas en efectivo + ingresos manuales − retiros`

Tarjetas, transferencias, otros métodos y crédito se muestran separados. El total vendido incluye crédito, pero ese importe no se considera dinero recibido en efectivo. Los abonos de créditos y devoluciones no forman parte de esta implementación.

## Historial y tickets

En **Ventas → Historial de ventas** se puede buscar por comprobante, cliente o documento y filtrar fechas, método, estado, cajero y turno. Los resultados se paginan y los importes del resumen corresponden al conjunto filtrado.

El cajero consulta exclusivamente sus ventas y sus turnos. ADMINISTRADOR y GERENCIA pueden consultar todos. GERENCIA tiene acceso de lectura. ADMINISTRADOR puede registrar movimientos y cerrar otros turnos, con su identidad registrada como responsable; para vender debe utilizar su propio turno.

**Detalle / ticket** permite revisar productos, cantidades, precios, total, pago, vuelto y turno, y usar la impresión rápida o descargar el PDF. El ticket marca las ventas anuladas cuando ya existen en la base; esta entrega no añade un procedimiento para anular o devolver ventas.

Las ventas anteriores siguen disponibles como **Sin turno** y no se atribuyen a cajas nuevas. Sus nombres de productos usan el catálogo actual si no existía una captura histórica. Las ventas nuevas conservan nombre y SKU al registrarse, para que un cambio de nombre posterior no altere el ticket.

## Integridad de la venta

El endpoint de venta ya no invoca el procedimiento anterior que hace su propio COMMIT. La API guarda cabecera, detalles, vínculo al turno y movimientos de inventario en una sola transacción. El trigger MySQL existente sigue siendo quien modifica el stock y calcula sus saldos; no se actualiza el stock dos veces.

- El turno se bloquea para coordinar cobros, movimientos y cierre.
- Se valida el almacén del turno, cliente activo, producto activo, cantidades fraccionables y stock disponible descontando reservas.
- El servidor calcula el subtotal con Decimal y determina el vuelto.
- El costo unitario procede de `productos.costo_promedio_pen`, ignorando cualquier costo enviado por el navegador.
- Si el promedio no está registrado o es cero, no se inventa un valor: se guarda como pendiente de verificar. El historial supervisor lo indica. No se recalculan costos de ventas antiguas ni se corrigen automáticamente las vistas anteriores de utilidad; los reportes de rentabilidad todavía requieren esa revisión.
- Reenviar el mismo número con los mismos datos devuelve la venta registrada sin volver a descontar inventario. Reutilizarlo con datos diferentes devuelve conflicto.
- Los ingresos y retiros también llevan una referencia única: repetir la misma operación no vuelve a alterar el saldo. Al cambiar sus datos se prepara una operación nueva.
- Si falla un detalle o un movimiento, se revierte la venta completa y se conserva el carrito en la interfaz.

El procedimiento `sp_registrar_venta` anterior se conserva por compatibilidad, pero no incorpora caja; integraciones externas deben usar el endpoint actualizado para participar del control de turnos.

## Instalación

La migración ya se aplicó a MySQL local. Es aditiva: crea `caja_turnos` y `caja_movimientos` y añade campos nullable a ventas y detalles. No asigna turnos a ventas anteriores ni modifica sus importes, precios o cantidades.

Para otra instalación o restauración de dumps anteriores:

```powershell
cd vento-backend
.\venv\Scripts\python.exe migrar_caja.py
```

Es idempotente. Debe ejecutarse después de crear las tablas originales y antes de usar esta versión de la API. Reiniciar backend y frontend; luego abrir una caja para continuar vendiendo. No se abrió ningún turno ni se registraron transacciones de prueba en la base comercial.

## Verificación

```powershell
# En vento-backend
.\venv\Scripts\python.exe -m unittest discover -s tests -v

# Prueba explícita de MySQL: requiere CREATE/DROP DATABASE.
.\venv\Scripts\python.exe tests/verificar_caja_mysql.py

# En vento-frontend
npm.cmd test
npm.cmd run build
npm.cmd run lint
```

La suite de backend usa SQLite en memoria con un trigger de inventario de prueba y cubre permisos, arqueo, métodos de pago, diferencias, cierre, reservas, costo del servidor, pagos insuficientes, atomicidad, idempotencia, historial y PDF.

La prueba adicional crea una base MySQL temporal con nombre aleatorio, copia únicamente estructuras e instala el trigger real de stock. Inserta datos sintéticos, verifica venta, costo, inventario, repetición, rollback y cierre concurrente bajo el aislamiento del servidor, y elimina exclusivamente esa base temporal al terminar. No copia datos de clientes ni operaciones comerciales.

Se comprobó que las ocho ventas existentes permanecen en la base comercial y que no se crearon turnos de prueba allí. No se hizo una prueba visual automatizada de navegador. Permanece la advertencia previa de TanStack Table en ESLint.

Resultado final: 48 pruebas del backend y 8 de caja aprobadas; prueba MySQL de concurrencia, idempotencia y rollback aprobada; compilación TypeScript/Vite correcta; ESLint sin errores (una advertencia previa). El historial, la consulta de caja y un ticket PDF histórico también se verificaron mediante peticiones ASGI contra MySQL local, solo en lectura.

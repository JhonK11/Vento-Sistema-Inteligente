# Fotografías de productos y mejoras de caja

Implementado el 17 de octubre de 2026.

La actualización posterior de caja por turno e historial se describe en [IMPLEMENTACION_CAJA_VENTAS.md](IMPLEMENTACION_CAJA_VENTAS.md). En esa versión el efectivo recibido y el vuelto ya se guardan en el servidor y las ventas nuevas requieren un turno abierto.

## Cómo cargar una foto

1. Inicia sesión como ADMINISTRADOR o ALMACEN.
2. Abre **Catálogo Visual** y busca el producto.
3. Pulsa **Añadir foto** o **Cambiar foto** en su tarjeta.
4. Selecciona una imagen JPG, PNG o WebP. Se sube al seleccionarla y aparece en el catálogo y la caja.

El mismo diálogo permite quitar la foto sin eliminar el producto. Los usuarios de ventas pueden visualizar las fotos, pero no cambiarlas. Los productos nuevos pueden recibir su fotografía después de crearlos.

El servidor acepta hasta 5 MiB y 16 megapíxeles, comprueba que el contenido realmente sea una imagen, corrige orientación, ajusta a un máximo de 1.200 × 1.200 píxeles y convierte a WebP. Elimina metadatos EXIF y usa fondo blanco para transparencias. SVG y otros formatos quedan rechazados. Los archivos se renombran con identificadores aleatorios y no se conserva el original.

## Uso de la caja

- Selecciona el almacén de origen: se consulta su stock disponible, descontando reservas.
- Busca por nombre, SKU o código de barras. La búsqueda por nombre ignora diferencias de mayúsculas y tildes.
- Pulsa una tarjeta con foto para agregar una unidad, o usa el formulario inferior para indicar cantidad y precio.
- **F4** enfoca el buscador. Escanear y pulsar **Enter** agrega el producto que coincida con el código de barras o SKU; también agrega una búsqueda con resultado único.
- Las tarjetas muestran lo que queda disponible después de las unidades del carrito. Se deshabilitan productos sin stock, suspendidos o con precio pendiente.
- Las cantidades se editan desde el carrito. Se admiten hasta tres decimales cuando la unidad de medida es fraccionable.
- En efectivo, introduce el importe recibido o usa **Monto exacto** y los botones de billetes. Se exige un importe suficiente para habilitar el cobro y se muestra el vuelto.
- **F2** registra el cobro. Mientras se envía, se bloquean la cabecera, el carrito y los siguientes envíos de la misma pantalla.
- El carrito se conserva si falla el registro y se vuelve a consultar el stock. Cambiar de almacén conserva los productos y bloquea el cobro si ya no hay stock suficiente.
- El comprobante en pantalla y la impresión rápida muestran efectivo recibido y vuelto. Estos dos datos siguen siendo locales a esa venta en el navegador: no se añadieron columnas de pagos y el PDF del servidor mantiene su contenido anterior.

El subtotal se suma usando cantidades enteras en milésimas y precios en céntimos, y se redondea al final, conforme al procedimiento actual de venta. Las validaciones de disponibilidad de la interfaz complementan los controles existentes de MySQL; no sustituyen una validación transaccional de reservas. La prevención de clics repetidos corresponde al envío en curso; no es un nuevo servicio de idempotencia distribuida.

## Base de datos y archivos

Se añadió la columna nullable `productos.imagen_url` mediante una migración aditiva. La migración ya se aplicó a la base local; no se alteraron cantidades de inventario, precios ni transacciones comerciales.

Para otra instalación o después de restaurar los dumps SQL anteriores, ejecutar antes de iniciar la versión actual:

```powershell
cd vento-backend
.\venv\Scripts\python.exe migrar_imagenes.py
```

El script es idempotente: si la columna existe, no la vuelve a crear. Requiere permisos de ALTER sobre la tabla de productos.

Las imágenes se guardan por defecto en `vento-backend/uploads/productos/`. Este directorio se excluye de Git y del contexto de construcción Docker; Compose lo conserva mediante un volumen enlazado del host. **Los respaldos deben incluir tanto MySQL como la carpeta de imágenes.** `PRODUCT_IMAGES_DIR` permite cambiar el directorio; si se modifica en Docker, también debe ajustarse el volumen.

Las fotografías se sirven como recursos públicos desde `/media/productos/…`, sin incluir tokens en sus enlaces. Las operaciones de carga y eliminación sí verifican autenticación y rol. Se deben usar fotografías de productos, no documentos privados.

Si el entorno todavía no dispone de Pillow, instalar las dependencias del backend actualizadas. En el entorno local ya estaba instalado y se verificó el soporte WebP. Reiniciar el backend para cargar los endpoints y recargar el frontend.

## Endpoints

| Operación | Método y ruta | Acceso |
| --- | --- | --- |
| Consultar productos con foto, código y stock | `GET /api/productos?almacen_id=1` | Usuario autenticado |
| Subir o reemplazar fotografía | `PUT /api/productos/{id}/imagen` | ADMINISTRADOR, ALMACEN |
| Quitar fotografía | `DELETE /api/productos/{id}/imagen` | ADMINISTRADOR, ALMACEN |
| Mostrar fotografía | `GET /media/productos/{archivo}.webp` | Recurso público |

La carga envía los bytes del archivo directamente con Content-Type `image/jpeg`, `image/png` o `image/webp`; no necesita multipart. El listado ya no corta silenciosamente los productos en 100 registros. En caja se muestran hasta 60 resultados a la vez y la búsqueda permite localizar los restantes.

## Validación

```powershell
# En vento-backend
.\venv\Scripts\python.exe -m unittest discover -s tests -v

# En vento-frontend (Node 24 en el entorno verificado)
npm.cmd test
npm.cmd run build
npm.cmd run lint
```

Las pruebas de imágenes usan SQLite y directorios temporales. Cubren permisos, contenido inválido, tamaño, resolución, transformación WebP, eliminación, reemplazo y conservación de la foto anterior ante un fallo de base de datos. También se comprueba el stock por almacén y los campos de foto/código del listado.

Las pruebas de caja cubren cantidades fraccionarias, stock acumulado entre líneas, cambio de almacén, productos suspendidos, importes no finitos, subtotal fraccionario y vuelto. Se verificó el listado contra los dos almacenes de MySQL local con consultas de lectura. No se registraron ventas ni compras reales para probar la interfaz.

La compilación y ESLint se incluyen en la verificación; sigue existiendo la advertencia previa de TanStack Table en Inventario. No se realizó una prueba visual automatizada de navegador.

Resultado final: 29 pruebas de backend y 8 pruebas de caja aprobadas, compilación TypeScript/Vite correcta y ESLint sin errores (una advertencia previa).

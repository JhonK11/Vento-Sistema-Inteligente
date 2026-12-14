-- Migración para Fase 3: Costeo Correcto (Landed Cost y Capital Inmovilizado)

-- 1. Añadir costo_promedio_pen a la tabla productos
ALTER TABLE productos
ADD COLUMN costo_promedio_pen DECIMAL(14,4) NOT NULL DEFAULT 0.0000 AFTER id_unidad;

-- 2. Actualizar el costo_promedio_pen inicial basado en el historial_precios de COSTO (si existe)
UPDATE productos p
LEFT JOIN (
    SELECT id_producto, valor
    FROM historial_precios
    WHERE tipo_precio = 'COSTO'
    AND id_historial_precio IN (
        SELECT MAX(id_historial_precio)
        FROM historial_precios
        WHERE tipo_precio = 'COSTO'
        GROUP BY id_producto
    )
) hp ON p.id_producto = hp.id_producto
SET p.costo_promedio_pen = IFNULL(hp.valor, 0);

-- 3. Modificar Stored Procedure de Compras para recalcular el Costo Promedio Ponderado
DELIMITER //

DROP PROCEDURE IF EXISTS sp_registrar_compra//

CREATE PROCEDURE sp_registrar_compra(
    IN p_numero_compra VARCHAR(30),
    IN p_id_proveedor BIGINT,
    IN p_id_usuario BIGINT,
    IN p_id_almacen BIGINT,
    IN p_moneda CHAR(3),
    IN p_tipo_cambio DECIMAL(10,5),
    IN p_subtotal DECIMAL(14,2),
    IN p_total DECIMAL(14,2),
    IN p_detalle_json JSON
)
BEGIN
    DECLARE v_id_compra BIGINT;
    DECLARE v_idx INT DEFAULT 0;
    DECLARE v_len INT;
    DECLARE v_id_producto BIGINT;
    DECLARE v_cantidad DECIMAL(14,3);
    DECLARE v_costo_unitario DECIMAL(14,4);
    DECLARE v_costo_unitario_pen DECIMAL(14,4);
    DECLARE v_stock_actual DECIMAL(14,3);
    DECLARE v_costo_prom_actual DECIMAL(14,4);
    DECLARE v_nuevo_costo_prom DECIMAL(14,4);
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- 1. Insertar Cabecera de Compra
    INSERT INTO compras (
        numero_compra, id_proveedor, id_usuario, id_almacen_destino, 
        fecha, moneda, tipo_cambio, subtotal, total, estado
    ) VALUES (
        p_numero_compra, p_id_proveedor, p_id_usuario, p_id_almacen, 
        NOW(), p_moneda, p_tipo_cambio, p_subtotal, p_total, 'RECIBIDA'
    );
    
    SET v_id_compra = LAST_INSERT_ID();

    -- 2. Iterar sobre el JSON de detalles
    SET v_len = JSON_LENGTH(p_detalle_json);
    
    WHILE v_idx < v_len DO
        SET v_id_producto = JSON_EXTRACT(p_detalle_json, CONCAT('$[', v_idx, '].id_producto'));
        SET v_cantidad = CAST(JSON_EXTRACT(p_detalle_json, CONCAT('$[', v_idx, '].cantidad')) AS DECIMAL(14,3));
        SET v_costo_unitario = CAST(JSON_EXTRACT(p_detalle_json, CONCAT('$[', v_idx, '].costo_unitario')) AS DECIMAL(14,4));
        
        -- Convertir costo a PEN si es USD
        IF p_moneda = 'USD' THEN
            SET v_costo_unitario_pen = v_costo_unitario * p_tipo_cambio;
        ELSE
            SET v_costo_unitario_pen = v_costo_unitario;
        END IF;

        -- Insertar Detalle
        INSERT INTO compras_detalle (id_compra, id_producto, cantidad, costo_unitario)
        VALUES (v_id_compra, v_id_producto, v_cantidad, v_costo_unitario);
        
        -- Calcular Costo Promedio Ponderado
        -- Formula: (Stock_Actual * Costo_Prom_Actual + Cantidad * Costo_Unitario_PEN) / (Stock_Actual + Cantidad)
        SELECT IFNULL(SUM(stock_actual), 0) INTO v_stock_actual
        FROM inventario WHERE id_producto = v_id_producto;
        
        SELECT costo_promedio_pen INTO v_costo_prom_actual
        FROM productos WHERE id_producto = v_id_producto;
        
        IF (v_stock_actual + v_cantidad) > 0 THEN
            SET v_nuevo_costo_prom = ((v_stock_actual * v_costo_prom_actual) + (v_cantidad * v_costo_unitario_pen)) / (v_stock_actual + v_cantidad);
        ELSE
            SET v_nuevo_costo_prom = v_costo_unitario_pen;
        END IF;

        -- Actualizar costo promedio en producto
        UPDATE productos SET costo_promedio_pen = v_nuevo_costo_prom WHERE id_producto = v_id_producto;

        -- Actualizar Historial de Precios
        INSERT INTO historial_precios (id_producto, tipo_precio, valor, fecha_inicio, id_usuario, motivo)
        VALUES (v_id_producto, 'COSTO', v_nuevo_costo_prom, NOW(), p_id_usuario, CONCAT('Compra ', p_numero_compra));

        -- Actualizar Inventario (Stock Físico)
        INSERT INTO inventario (id_producto, id_almacen, stock_actual)
        VALUES (v_id_producto, p_id_almacen, v_cantidad)
        ON DUPLICATE KEY UPDATE stock_actual = stock_actual + v_cantidad;
        
        -- Registrar Movimiento de Inventario Kardex
        INSERT INTO movimientos_inventario (
            id_producto, id_almacen, tipo_movimiento, cantidad, 
            saldo_stock, costo_unitario, fecha, id_usuario, referencia_documento
        ) VALUES (
            v_id_producto, p_id_almacen, 'ENTRADA_COMPRA', v_cantidad, 
            v_stock_actual + v_cantidad, v_costo_unitario_pen, NOW(), p_id_usuario, p_numero_compra
        );

        SET v_idx = v_idx + 1;
    END WHILE;

    COMMIT;
END //
DELIMITER ;

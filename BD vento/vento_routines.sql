-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: vento
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Temporary view structure for view `v_productos_mayor_margen`
--

DROP TABLE IF EXISTS `v_productos_mayor_margen`;
/*!50001 DROP VIEW IF EXISTS `v_productos_mayor_margen`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_productos_mayor_margen` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`,
 1 AS `utilidad_bruta`,
 1 AS `margen_pct_promedio`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_stockouts_recientes`
--

DROP TABLE IF EXISTS `v_stockouts_recientes`;
/*!50001 DROP VIEW IF EXISTS `v_stockouts_recientes`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_stockouts_recientes` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`,
 1 AS `id_almacen`,
 1 AS `almacen`,
 1 AS `fecha`,
 1 AS `stock_final`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_stock_disponible`
--

DROP TABLE IF EXISTS `v_stock_disponible`;
/*!50001 DROP VIEW IF EXISTS `v_stock_disponible`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_stock_disponible` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `producto`,
 1 AS `id_almacen`,
 1 AS `almacen`,
 1 AS `stock_actual`,
 1 AS `stock_reservado`,
 1 AS `stock_disponible`,
 1 AS `stock_minimo`,
 1 AS `stock_maximo`,
 1 AS `punto_reorden`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_productos_por_reponer`
--

DROP TABLE IF EXISTS `v_productos_por_reponer`;
/*!50001 DROP VIEW IF EXISTS `v_productos_por_reponer`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_productos_por_reponer` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`,
 1 AS `id_almacen`,
 1 AS `almacen`,
 1 AS `stock_disponible`,
 1 AS `punto_reorden`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_importaciones_en_transito`
--

DROP TABLE IF EXISTS `v_importaciones_en_transito`;
/*!50001 DROP VIEW IF EXISTS `v_importaciones_en_transito`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_importaciones_en_transito` AS SELECT 
 1 AS `id_importacion`,
 1 AS `numero_importacion`,
 1 AS `proveedor`,
 1 AS `estado`,
 1 AS `fecha_embarque`,
 1 AS `fecha_llegada_estimada`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_rotacion_inventario`
--

DROP TABLE IF EXISTS `v_rotacion_inventario`;
/*!50001 DROP VIEW IF EXISTS `v_rotacion_inventario`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_rotacion_inventario` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`,
 1 AS `id_almacen`,
 1 AS `consumo_90d`,
 1 AS `stock_promedio`,
 1 AS `rotacion`,
 1 AS `dias_inventario`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_compras_pendientes`
--

DROP TABLE IF EXISTS `v_compras_pendientes`;
/*!50001 DROP VIEW IF EXISTS `v_compras_pendientes`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_compras_pendientes` AS SELECT 
 1 AS `id_compra`,
 1 AS `numero_compra`,
 1 AS `proveedor`,
 1 AS `fecha`,
 1 AS `total`,
 1 AS `estado`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_alertas_abiertas`
--

DROP TABLE IF EXISTS `v_alertas_abiertas`;
/*!50001 DROP VIEW IF EXISTS `v_alertas_abiertas`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_alertas_abiertas` AS SELECT 
 1 AS `id_alerta`,
 1 AS `tipo`,
 1 AS `prioridad`,
 1 AS `mensaje`,
 1 AS `fecha`,
 1 AS `sku`,
 1 AS `producto`,
 1 AS `almacen`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_ventas_diarias`
--

DROP TABLE IF EXISTS `v_ventas_diarias`;
/*!50001 DROP VIEW IF EXISTS `v_ventas_diarias`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_ventas_diarias` AS SELECT 
 1 AS `fecha`,
 1 AS `id_almacen`,
 1 AS `almacen`,
 1 AS `num_ventas`,
 1 AS `unidades_vendidas`,
 1 AS `ingreso_bruto`,
 1 AS `costo_total`,
 1 AS `utilidad_bruta`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_stock_critico`
--

DROP TABLE IF EXISTS `v_stock_critico`;
/*!50001 DROP VIEW IF EXISTS `v_stock_critico`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_stock_critico` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`,
 1 AS `id_almacen`,
 1 AS `almacen`,
 1 AS `stock_actual`,
 1 AS `stock_minimo`,
 1 AS `punto_reorden`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_clasificacion_abc_vigente`
--

DROP TABLE IF EXISTS `v_clasificacion_abc_vigente`;
/*!50001 DROP VIEW IF EXISTS `v_clasificacion_abc_vigente`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_clasificacion_abc_vigente` AS SELECT 
 1 AS `id_clasificacion_abc`,
 1 AS `id_producto`,
 1 AS `id_parametro_abc`,
 1 AS `periodo_inicio`,
 1 AS `periodo_fin`,
 1 AS `valor_consumo`,
 1 AS `porcentaje_acumulado`,
 1 AS `categoria`,
 1 AS `fecha_calculo`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_productos_mas_vendidos`
--

DROP TABLE IF EXISTS `v_productos_mas_vendidos`;
/*!50001 DROP VIEW IF EXISTS `v_productos_mas_vendidos`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_productos_mas_vendidos` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`,
 1 AS `unidades_vendidas`,
 1 AS `ingreso_total`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_ventas_mensuales`
--

DROP TABLE IF EXISTS `v_ventas_mensuales`;
/*!50001 DROP VIEW IF EXISTS `v_ventas_mensuales`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_ventas_mensuales` AS SELECT 
 1 AS `periodo`,
 1 AS `id_almacen`,
 1 AS `almacen`,
 1 AS `unidades_vendidas`,
 1 AS `ingreso_bruto`,
 1 AS `utilidad_bruta`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `v_productos_sin_movimiento`
--

DROP TABLE IF EXISTS `v_productos_sin_movimiento`;
/*!50001 DROP VIEW IF EXISTS `v_productos_sin_movimiento`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_productos_sin_movimiento` AS SELECT 
 1 AS `id_producto`,
 1 AS `sku`,
 1 AS `nombre`*/;
SET character_set_client = @saved_cs_client;

--
-- Final view structure for view `v_productos_mayor_margen`
--

/*!50001 DROP VIEW IF EXISTS `v_productos_mayor_margen`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_productos_mayor_margen` AS select `p`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre`,sum((`vd`.`cantidad` * (`vd`.`precio_unitario` - `vd`.`costo_unitario`))) AS `utilidad_bruta`,round((avg(((`vd`.`precio_unitario` - `vd`.`costo_unitario`) / nullif(`vd`.`precio_unitario`,0))) * 100),2) AS `margen_pct_promedio` from ((`ventas_detalle` `vd` join `ventas` `v` on((`v`.`id_venta` = `vd`.`id_venta`))) join `productos` `p` on((`p`.`id_producto` = `vd`.`id_producto`))) where (`v`.`estado` = 'EMITIDA') group by `p`.`id_producto`,`p`.`sku`,`p`.`nombre` order by `utilidad_bruta` desc */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_stockouts_recientes`
--

/*!50001 DROP VIEW IF EXISTS `v_stockouts_recientes`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_stockouts_recientes` AS select `ihd`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre`,`ihd`.`id_almacen` AS `id_almacen`,`a`.`nombre` AS `almacen`,`ihd`.`fecha` AS `fecha`,`ihd`.`stock_final` AS `stock_final` from ((`inventario_historico_diario` `ihd` join `productos` `p` on((`p`.`id_producto` = `ihd`.`id_producto`))) join `almacenes` `a` on((`a`.`id_almacen` = `ihd`.`id_almacen`))) where ((`ihd`.`dias_stockout` = 1) and (`ihd`.`fecha` >= (curdate() - interval 30 day))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_stock_disponible`
--

/*!50001 DROP VIEW IF EXISTS `v_stock_disponible`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_stock_disponible` AS select `i`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `producto`,`i`.`id_almacen` AS `id_almacen`,`a`.`nombre` AS `almacen`,`i`.`stock_actual` AS `stock_actual`,`i`.`stock_reservado` AS `stock_reservado`,(`i`.`stock_actual` - `i`.`stock_reservado`) AS `stock_disponible`,`i`.`stock_minimo` AS `stock_minimo`,`i`.`stock_maximo` AS `stock_maximo`,`i`.`punto_reorden` AS `punto_reorden` from ((`inventario` `i` join `productos` `p` on((`p`.`id_producto` = `i`.`id_producto`))) join `almacenes` `a` on((`a`.`id_almacen` = `i`.`id_almacen`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_productos_por_reponer`
--

/*!50001 DROP VIEW IF EXISTS `v_productos_por_reponer`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_productos_por_reponer` AS select `p`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre`,`i`.`id_almacen` AS `id_almacen`,`a`.`nombre` AS `almacen`,(`i`.`stock_actual` - `i`.`stock_reservado`) AS `stock_disponible`,`i`.`punto_reorden` AS `punto_reorden` from ((`inventario` `i` join `productos` `p` on((`p`.`id_producto` = `i`.`id_producto`))) join `almacenes` `a` on((`a`.`id_almacen` = `i`.`id_almacen`))) where ((`i`.`punto_reorden` is not null) and ((`i`.`stock_actual` - `i`.`stock_reservado`) <= `i`.`punto_reorden`) and (`p`.`estado` = 'ACTIVO')) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_importaciones_en_transito`
--

/*!50001 DROP VIEW IF EXISTS `v_importaciones_en_transito`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_importaciones_en_transito` AS select `imp`.`id_importacion` AS `id_importacion`,`imp`.`numero_importacion` AS `numero_importacion`,`pr`.`razon_social` AS `proveedor`,`imp`.`estado` AS `estado`,`imp`.`fecha_embarque` AS `fecha_embarque`,`imp`.`fecha_llegada_estimada` AS `fecha_llegada_estimada` from (`importaciones` `imp` join `proveedores` `pr` on((`pr`.`id_proveedor` = `imp`.`id_proveedor`))) where (`imp`.`estado` in ('CONFIRMADA','EN_PREPARACION','EN_TRANSITO','ADUANAS')) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_rotacion_inventario`
--

/*!50001 DROP VIEW IF EXISTS `v_rotacion_inventario`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_rotacion_inventario` AS select `ihd`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre`,`ihd`.`id_almacen` AS `id_almacen`,sum(`ihd`.`unidades_vendidas`) AS `consumo_90d`,avg(((`ihd`.`stock_inicial` + `ihd`.`stock_final`) / 2)) AS `stock_promedio`,round((sum(`ihd`.`unidades_vendidas`) / nullif(avg(((`ihd`.`stock_inicial` + `ihd`.`stock_final`) / 2)),0)),3) AS `rotacion`,round((90 / nullif((sum(`ihd`.`unidades_vendidas`) / nullif(avg(((`ihd`.`stock_inicial` + `ihd`.`stock_final`) / 2)),0)),0)),1) AS `dias_inventario` from (`inventario_historico_diario` `ihd` join `productos` `p` on((`p`.`id_producto` = `ihd`.`id_producto`))) where (`ihd`.`fecha` >= (curdate() - interval 90 day)) group by `ihd`.`id_producto`,`p`.`sku`,`p`.`nombre`,`ihd`.`id_almacen` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_compras_pendientes`
--

/*!50001 DROP VIEW IF EXISTS `v_compras_pendientes`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_compras_pendientes` AS select `c`.`id_compra` AS `id_compra`,`c`.`numero_compra` AS `numero_compra`,`pr`.`razon_social` AS `proveedor`,`c`.`fecha` AS `fecha`,`c`.`total` AS `total`,`c`.`estado` AS `estado` from (`compras` `c` join `proveedores` `pr` on((`pr`.`id_proveedor` = `c`.`id_proveedor`))) where (`c`.`estado` = 'PENDIENTE') */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_alertas_abiertas`
--

/*!50001 DROP VIEW IF EXISTS `v_alertas_abiertas`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_alertas_abiertas` AS select `al`.`id_alerta` AS `id_alerta`,`al`.`tipo` AS `tipo`,`al`.`prioridad` AS `prioridad`,`al`.`mensaje` AS `mensaje`,`al`.`fecha` AS `fecha`,`p`.`sku` AS `sku`,`p`.`nombre` AS `producto`,`a`.`nombre` AS `almacen` from ((`alertas` `al` left join `productos` `p` on((`p`.`id_producto` = `al`.`id_producto`))) left join `almacenes` `a` on((`a`.`id_almacen` = `al`.`id_almacen`))) where (`al`.`estado` = 'ABIERTA') order by field(`al`.`prioridad`,'CRITICA','ALTA','MEDIA','BAJA'),`al`.`fecha` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_ventas_diarias`
--

/*!50001 DROP VIEW IF EXISTS `v_ventas_diarias`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_ventas_diarias` AS select cast(`v`.`fecha` as date) AS `fecha`,`v`.`id_almacen` AS `id_almacen`,`a`.`nombre` AS `almacen`,count(distinct `v`.`id_venta`) AS `num_ventas`,sum(`vd`.`cantidad`) AS `unidades_vendidas`,sum((`vd`.`cantidad` * `vd`.`precio_unitario`)) AS `ingreso_bruto`,sum((`vd`.`cantidad` * `vd`.`costo_unitario`)) AS `costo_total`,sum((`vd`.`cantidad` * (`vd`.`precio_unitario` - `vd`.`costo_unitario`))) AS `utilidad_bruta` from ((`ventas` `v` join `ventas_detalle` `vd` on((`vd`.`id_venta` = `v`.`id_venta`))) join `almacenes` `a` on((`a`.`id_almacen` = `v`.`id_almacen`))) where (`v`.`estado` = 'EMITIDA') group by cast(`v`.`fecha` as date),`v`.`id_almacen`,`a`.`nombre` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_stock_critico`
--

/*!50001 DROP VIEW IF EXISTS `v_stock_critico`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_stock_critico` AS select `p`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre`,`i`.`id_almacen` AS `id_almacen`,`a`.`nombre` AS `almacen`,`i`.`stock_actual` AS `stock_actual`,`i`.`stock_minimo` AS `stock_minimo`,`i`.`punto_reorden` AS `punto_reorden` from ((`inventario` `i` join `productos` `p` on((`p`.`id_producto` = `i`.`id_producto`))) join `almacenes` `a` on((`a`.`id_almacen` = `i`.`id_almacen`))) where ((`i`.`stock_actual` <= `i`.`stock_minimo`) and (`p`.`estado` = 'ACTIVO')) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_clasificacion_abc_vigente`
--

/*!50001 DROP VIEW IF EXISTS `v_clasificacion_abc_vigente`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_clasificacion_abc_vigente` AS select `c`.`id_clasificacion_abc` AS `id_clasificacion_abc`,`c`.`id_producto` AS `id_producto`,`c`.`id_parametro_abc` AS `id_parametro_abc`,`c`.`periodo_inicio` AS `periodo_inicio`,`c`.`periodo_fin` AS `periodo_fin`,`c`.`valor_consumo` AS `valor_consumo`,`c`.`porcentaje_acumulado` AS `porcentaje_acumulado`,`c`.`categoria` AS `categoria`,`c`.`fecha_calculo` AS `fecha_calculo` from (`clasificacion_abc` `c` join (select `clasificacion_abc`.`id_producto` AS `id_producto`,max(`clasificacion_abc`.`fecha_calculo`) AS `max_fecha` from `clasificacion_abc` group by `clasificacion_abc`.`id_producto`) `ult` on(((`ult`.`id_producto` = `c`.`id_producto`) and (`ult`.`max_fecha` = `c`.`fecha_calculo`)))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_productos_mas_vendidos`
--

/*!50001 DROP VIEW IF EXISTS `v_productos_mas_vendidos`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_productos_mas_vendidos` AS select `p`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre`,sum(`vd`.`cantidad`) AS `unidades_vendidas`,sum((`vd`.`cantidad` * `vd`.`precio_unitario`)) AS `ingreso_total` from ((`ventas_detalle` `vd` join `ventas` `v` on((`v`.`id_venta` = `vd`.`id_venta`))) join `productos` `p` on((`p`.`id_producto` = `vd`.`id_producto`))) where ((`v`.`estado` = 'EMITIDA') and (`v`.`fecha` >= (curdate() - interval 30 day))) group by `p`.`id_producto`,`p`.`sku`,`p`.`nombre` order by `unidades_vendidas` desc */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_ventas_mensuales`
--

/*!50001 DROP VIEW IF EXISTS `v_ventas_mensuales`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_ventas_mensuales` AS select date_format(`v`.`fecha`,'%Y-%m') AS `periodo`,`v`.`id_almacen` AS `id_almacen`,`a`.`nombre` AS `almacen`,sum(`vd`.`cantidad`) AS `unidades_vendidas`,sum((`vd`.`cantidad` * `vd`.`precio_unitario`)) AS `ingreso_bruto`,sum((`vd`.`cantidad` * (`vd`.`precio_unitario` - `vd`.`costo_unitario`))) AS `utilidad_bruta` from ((`ventas` `v` join `ventas_detalle` `vd` on((`vd`.`id_venta` = `v`.`id_venta`))) join `almacenes` `a` on((`a`.`id_almacen` = `v`.`id_almacen`))) where (`v`.`estado` = 'EMITIDA') group by date_format(`v`.`fecha`,'%Y-%m'),`v`.`id_almacen`,`a`.`nombre` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `v_productos_sin_movimiento`
--

/*!50001 DROP VIEW IF EXISTS `v_productos_sin_movimiento`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `v_productos_sin_movimiento` AS select `p`.`id_producto` AS `id_producto`,`p`.`sku` AS `sku`,`p`.`nombre` AS `nombre` from `productos` `p` where ((`p`.`estado` = 'ACTIVO') and exists(select 1 from (`ventas_detalle` `vd` join `ventas` `v` on((`v`.`id_venta` = `vd`.`id_venta`))) where ((`vd`.`id_producto` = `p`.`id_producto`) and (`v`.`estado` = 'EMITIDA') and (`v`.`fecha` >= (curdate() - interval 90 day)))) is false) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:22

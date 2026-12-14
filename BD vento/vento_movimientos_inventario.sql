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
-- Table structure for table `movimientos_inventario`
--

DROP TABLE IF EXISTS `movimientos_inventario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `movimientos_inventario` (
  `id_movimiento` bigint unsigned NOT NULL AUTO_INCREMENT,
  `id_producto` bigint unsigned NOT NULL,
  `id_almacen` bigint unsigned NOT NULL,
  `id_lote` bigint unsigned DEFAULT NULL,
  `tipo_movimiento` enum('COMPRA','VENTA','DEVOLUCION_COMPRA','DEVOLUCION_VENTA','AJUSTE_ENTRADA','AJUSTE_SALIDA','TRASLADO_ENTRADA','TRASLADO_SALIDA','MERMA','PRODUCTO_DEFECTUOSO','OTROS_AJUSTES') COLLATE utf8mb4_unicode_ci NOT NULL,
  `cantidad` decimal(14,3) NOT NULL,
  `stock_anterior` decimal(14,3) NOT NULL,
  `stock_posterior` decimal(14,3) NOT NULL,
  `costo_unitario` decimal(14,4) NOT NULL,
  `motivo` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `referencia_tipo` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `referencia_id` bigint unsigned DEFAULT NULL,
  `id_usuario` bigint unsigned NOT NULL,
  `fecha` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_movimiento`),
  KEY `fk_movinv_almacen` (`id_almacen`),
  KEY `fk_movinv_lote` (`id_lote`),
  KEY `fk_movinv_usuario` (`id_usuario`),
  KEY `ix_movinv_producto_almacen_fecha` (`id_producto`,`id_almacen`,`fecha`),
  KEY `ix_movinv_tipo` (`tipo_movimiento`),
  KEY `ix_movinv_referencia` (`referencia_tipo`,`referencia_id`),
  CONSTRAINT `fk_movinv_almacen` FOREIGN KEY (`id_almacen`) REFERENCES `almacenes` (`id_almacen`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_movinv_lote` FOREIGN KEY (`id_lote`) REFERENCES `lotes` (`id_lote`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_movinv_producto` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_movinv_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_movinv_cantidad` CHECK ((`cantidad` > 0)),
  CONSTRAINT `chk_movinv_stockpost` CHECK ((`stock_posterior` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `movimientos_inventario`
--

LOCK TABLES `movimientos_inventario` WRITE;
/*!40000 ALTER TABLE `movimientos_inventario` DISABLE KEYS */;
INSERT INTO `movimientos_inventario` VALUES (1,1,1,1,'COMPRA',500.000,0.000,500.000,31.5967,NULL,'COMPRA',1,2,'2026-09-23 11:48:27'),(2,2,1,2,'COMPRA',200.000,0.000,200.000,66.3900,NULL,'COMPRA',1,2,'2026-09-23 11:48:27'),(3,3,1,3,'COMPRA',100.000,0.000,100.000,166.6164,NULL,'COMPRA',1,2,'2026-09-23 11:48:27'),(4,4,1,NULL,'COMPRA',80.000,0.000,80.000,22.0000,NULL,'COMPRA',2,2,'2026-09-23 11:48:27'),(5,5,1,4,'COMPRA',300.000,0.000,300.000,18.5000,NULL,'COMPRA',3,2,'2026-09-23 11:48:27'),(6,1,1,1,'VENTA',3.000,500.000,497.000,31.5967,NULL,'VENTA',1,4,'2026-09-23 11:48:27'),(7,2,1,2,'VENTA',10.000,200.000,190.000,66.3900,NULL,'VENTA',2,4,'2026-09-23 11:48:27'),(8,5,1,4,'VENTA',20.000,300.000,280.000,18.5000,NULL,'VENTA',2,4,'2026-09-23 11:48:27'),(9,3,1,3,'VENTA',2.000,100.000,98.000,166.6164,NULL,'VENTA',3,4,'2026-09-23 11:48:27'),(10,4,1,NULL,'VENTA',4.000,80.000,76.000,22.0000,NULL,'VENTA',3,4,'2026-09-23 11:48:27'),(11,1,1,1,'DEVOLUCION_VENTA',1.000,497.000,498.000,31.5967,NULL,'DEVOLUCION_VENTA',1,4,'2026-09-23 11:48:27'),(12,2,1,2,'MERMA',1.000,190.000,189.000,66.3900,'Caja aplastada durante manipulación en almacén','MERMA',1,3,'2026-09-23 11:48:27'),(13,1,1,1,'TRASLADO_SALIDA',100.000,498.000,398.000,31.5967,NULL,'TRASLADO',1,3,'2026-09-23 11:48:27'),(14,1,2,1,'TRASLADO_ENTRADA',100.000,0.000,100.000,31.5967,NULL,'TRASLADO',1,3,'2026-09-23 11:48:27'),(15,5,1,4,'TRASLADO_SALIDA',50.000,280.000,230.000,18.5000,NULL,'TRASLADO',1,3,'2026-09-23 11:48:27'),(16,5,2,4,'TRASLADO_ENTRADA',50.000,0.000,50.000,18.5000,NULL,'TRASLADO',1,3,'2026-09-23 11:48:27'),(17,1,1,NULL,'VENTA',1.000,398.000,397.000,18.5000,NULL,'VENTA',4,1,'2026-09-25 17:53:58'),(18,2,2,NULL,'COMPRA',20.000,0.000,20.000,110.0000,NULL,'COMPRA',4,1,'2026-10-01 16:34:24'),(19,2,1,NULL,'VENTA',10.000,189.000,179.000,0.0000,NULL,'VENTA',7,1,'2026-10-01 16:42:34'),(20,5,1,NULL,'VENTA',10.000,230.000,220.000,0.0000,NULL,'VENTA',8,1,'2026-10-05 18:27:14');
/*!40000 ALTER TABLE `movimientos_inventario` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:20

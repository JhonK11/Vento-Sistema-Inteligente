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
-- Table structure for table `auditoria`
--

DROP TABLE IF EXISTS `auditoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auditoria` (
  `id_auditoria` bigint unsigned NOT NULL AUTO_INCREMENT,
  `id_usuario` bigint unsigned DEFAULT NULL,
  `fecha_hora` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `accion` enum('INSERT','UPDATE','DELETE','LOGIN','LOGIN_FALLIDO') COLLATE utf8mb4_unicode_ci NOT NULL,
  `tabla_afectada` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `id_registro` bigint unsigned DEFAULT NULL,
  `valor_anterior` json DEFAULT NULL,
  `valor_nuevo` json DEFAULT NULL,
  `ip_origen` varchar(45) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id_auditoria`),
  KEY `fk_auditoria_usuario` (`id_usuario`),
  KEY `ix_auditoria_tabla_registro` (`tabla_afectada`,`id_registro`),
  KEY `ix_auditoria_fecha` (`fecha_hora`),
  CONSTRAINT `fk_auditoria_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=40 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auditoria`
--

LOCK TABLES `auditoria` WRITE;
/*!40000 ALTER TABLE `auditoria` DISABLE KEYS */;
INSERT INTO `auditoria` VALUES (1,NULL,'2026-09-23 11:48:27.144494','UPDATE','usuarios',2,'{\"estado\": 1, \"id_rol\": 1}','{\"estado\": 1, \"id_rol\": 3}',NULL),(2,NULL,'2026-09-23 11:48:27.151695','UPDATE','usuarios',3,'{\"estado\": 1, \"id_rol\": 1}','{\"estado\": 1, \"id_rol\": 4}',NULL),(3,NULL,'2026-09-23 11:48:27.156913','UPDATE','usuarios',4,'{\"estado\": 1, \"id_rol\": 1}','{\"estado\": 1, \"id_rol\": 5}',NULL),(4,NULL,'2026-09-23 11:48:27.161661','UPDATE','usuarios',5,'{\"estado\": 1, \"id_rol\": 1}','{\"estado\": 1, \"id_rol\": 2}',NULL),(5,NULL,'2026-09-23 11:48:27.321059','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 500.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(6,NULL,'2026-09-23 11:48:27.324438','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 200.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(7,NULL,'2026-09-23 11:48:27.325146','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 3, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 3, \"stock_actual\": 100.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(8,NULL,'2026-09-23 11:48:27.338185','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 4, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 4, \"stock_actual\": 80.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(9,NULL,'2026-09-23 11:48:27.345031','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 300.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(10,1,'2026-09-23 11:48:27.349051','INSERT','historial_precios',1,NULL,'{\"valor\": 39.9000, \"motivo\": \"Lanzamiento\", \"id_producto\": 1, \"tipo_precio\": \"VENTA\"}',NULL),(11,1,'2026-09-23 11:48:27.352903','INSERT','historial_precios',2,NULL,'{\"valor\": 79.9000, \"motivo\": \"Lanzamiento\", \"id_producto\": 2, \"tipo_precio\": \"VENTA\"}',NULL),(12,1,'2026-09-23 11:48:27.356717','INSERT','historial_precios',3,NULL,'{\"valor\": 189.9000, \"motivo\": \"Lanzamiento\", \"id_producto\": 3, \"tipo_precio\": \"VENTA\"}',NULL),(13,1,'2026-09-23 11:48:27.360066','INSERT','historial_precios',4,NULL,'{\"valor\": 45.0000, \"motivo\": \"Lanzamiento\", \"id_producto\": 4, \"tipo_precio\": \"VENTA\"}',NULL),(14,1,'2026-09-23 11:48:27.363142','INSERT','historial_precios',5,NULL,'{\"valor\": 24.9000, \"motivo\": \"Lanzamiento\", \"id_producto\": 5, \"tipo_precio\": \"VENTA\"}',NULL),(15,NULL,'2026-09-23 11:48:27.370452','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 500.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 497.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(16,NULL,'2026-09-23 11:48:27.376858','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 200.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 190.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(17,NULL,'2026-09-23 11:48:27.377629','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 300.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 280.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(18,NULL,'2026-09-23 11:48:27.384128','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 3, \"stock_actual\": 100.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 3, \"stock_actual\": 98.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(19,NULL,'2026-09-23 11:48:27.384869','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 4, \"stock_actual\": 80.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 4, \"stock_actual\": 76.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(20,NULL,'2026-09-23 11:48:27.403453','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 497.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 498.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(21,NULL,'2026-09-23 11:48:27.415473','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 190.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 189.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(22,NULL,'2026-09-23 11:48:27.423933','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 498.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 398.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(23,NULL,'2026-09-23 11:48:27.424666','UPDATE','inventario',NULL,'{\"id_almacen\": 2, \"id_producto\": 1, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 2, \"id_producto\": 1, \"stock_actual\": 100.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(24,NULL,'2026-09-23 11:48:27.425522','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 280.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 230.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(25,NULL,'2026-09-23 11:48:27.426067','UPDATE','inventario',NULL,'{\"id_almacen\": 2, \"id_producto\": 5, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 2, \"id_producto\": 5, \"stock_actual\": 50.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(26,NULL,'2026-09-25 17:53:58.734503','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 398.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 1, \"stock_actual\": 397.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(27,NULL,'2026-10-01 16:34:24.784895','UPDATE','inventario',NULL,'{\"id_almacen\": 2, \"id_producto\": 2, \"stock_actual\": 0.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 2, \"id_producto\": 2, \"stock_actual\": 20.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(28,NULL,'2026-10-01 16:42:34.253075','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 189.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 2, \"stock_actual\": 179.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(29,NULL,'2026-10-05 18:27:14.230015','UPDATE','inventario',NULL,'{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 230.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}','{\"id_almacen\": 1, \"id_producto\": 5, \"stock_actual\": 220.000, \"stock_maximo\": null, \"stock_minimo\": 0.000}',NULL),(35,NULL,'2026-10-07 18:35:33.022457','UPDATE','productos',1,'{\"sku\": \"AUD-001\", \"estado\": \"ACTIVO\", \"nombre\": \"Audífonos Bluetooth SoundMax X1\", \"id_marca\": 1, \"id_categoria\": 8}','{\"sku\": \"AUD-001\", \"estado\": \"ACTIVO\", \"nombre\": \"Audífonos Bluetooth SoundMax X1\", \"id_marca\": 1, \"id_categoria\": 8}',NULL),(36,NULL,'2026-10-07 18:35:33.022457','UPDATE','productos',2,'{\"sku\": \"PAR-002\", \"estado\": \"ACTIVO\", \"nombre\": \"Parlante Bluetooth SoundMax P20\", \"id_marca\": 1, \"id_categoria\": 9}','{\"sku\": \"PAR-002\", \"estado\": \"ACTIVO\", \"nombre\": \"Parlante Bluetooth SoundMax P20\", \"id_marca\": 1, \"id_categoria\": 9}',NULL),(37,NULL,'2026-10-07 18:35:33.022457','UPDATE','productos',3,'{\"sku\": \"HTA-003\", \"estado\": \"ACTIVO\", \"nombre\": \"Taladro Percutor ProTool 650W\", \"id_marca\": 2, \"id_categoria\": 7}','{\"sku\": \"HTA-003\", \"estado\": \"ACTIVO\", \"nombre\": \"Taladro Percutor ProTool 650W\", \"id_marca\": 2, \"id_categoria\": 7}',NULL),(38,NULL,'2026-10-07 18:35:33.022457','UPDATE','productos',4,'{\"sku\": \"HTA-004\", \"estado\": \"ACTIVO\", \"nombre\": \"Juego de Destornilladores CasaFuerte (6 pzs)\", \"id_marca\": 3, \"id_categoria\": 6}','{\"sku\": \"HTA-004\", \"estado\": \"ACTIVO\", \"nombre\": \"Juego de Destornilladores CasaFuerte (6 pzs)\", \"id_marca\": 3, \"id_categoria\": 6}',NULL),(39,NULL,'2026-10-07 18:35:33.022457','UPDATE','productos',5,'{\"sku\": \"ABR-005\", \"estado\": \"ACTIVO\", \"nombre\": \"Arroz Extra NutriPro 5kg\", \"id_marca\": 4, \"id_categoria\": 3}','{\"sku\": \"ABR-005\", \"estado\": \"ACTIVO\", \"nombre\": \"Arroz Extra NutriPro 5kg\", \"id_marca\": 4, \"id_categoria\": 3}',NULL);
/*!40000 ALTER TABLE `auditoria` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:15

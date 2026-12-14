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
-- Table structure for table `importaciones_detalle`
--

DROP TABLE IF EXISTS `importaciones_detalle`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `importaciones_detalle` (
  `id_importacion_detalle` bigint unsigned NOT NULL AUTO_INCREMENT,
  `id_importacion` bigint unsigned NOT NULL,
  `id_producto` bigint unsigned NOT NULL,
  `cantidad` decimal(14,3) NOT NULL,
  `costo_unitario_origen` decimal(14,4) NOT NULL,
  `costo_unitario_aterrizado` decimal(14,4) DEFAULT NULL,
  `peso_total_kg` decimal(12,3) DEFAULT NULL,
  `volumen_total_m3` decimal(12,4) DEFAULT NULL,
  PRIMARY KEY (`id_importacion_detalle`),
  UNIQUE KEY `uq_impdet_import_producto` (`id_importacion`,`id_producto`),
  KEY `ix_impdet_producto` (`id_producto`),
  CONSTRAINT `fk_impdet_importacion` FOREIGN KEY (`id_importacion`) REFERENCES `importaciones` (`id_importacion`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_impdet_producto` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_impdet_cantidad` CHECK ((`cantidad` > 0)),
  CONSTRAINT `chk_impdet_costo_aterrizado` CHECK (((`costo_unitario_aterrizado` is null) or (`costo_unitario_aterrizado` >= 0))),
  CONSTRAINT `chk_impdet_costo_origen` CHECK ((`costo_unitario_origen` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `importaciones_detalle`
--

LOCK TABLES `importaciones_detalle` WRITE;
/*!40000 ALTER TABLE `importaciones_detalle` DISABLE KEYS */;
INSERT INTO `importaciones_detalle` VALUES (1,1,1,500.000,6.5000,31.5967,75.000,0.4000),(2,1,2,200.000,12.0000,66.3900,130.000,0.6400),(3,1,3,100.000,28.0000,166.6164,180.000,0.9000);
/*!40000 ALTER TABLE `importaciones_detalle` ENABLE KEYS */;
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

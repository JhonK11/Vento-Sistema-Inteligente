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
-- Table structure for table `lotes`
--

DROP TABLE IF EXISTS `lotes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `lotes` (
  `id_lote` bigint unsigned NOT NULL AUTO_INCREMENT,
  `numero_lote` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `id_producto` bigint unsigned NOT NULL,
  `id_almacen` bigint unsigned NOT NULL,
  `id_proveedor` bigint unsigned DEFAULT NULL,
  `id_importacion` bigint unsigned DEFAULT NULL,
  `fecha_ingreso` date NOT NULL,
  `fecha_vencimiento` date DEFAULT NULL,
  `cantidad_inicial` decimal(14,3) NOT NULL,
  `cantidad_actual` decimal(14,3) NOT NULL,
  `estado` enum('ACTIVO','AGOTADO','VENCIDO','BLOQUEADO') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'ACTIVO',
  PRIMARY KEY (`id_lote`),
  UNIQUE KEY `uq_lotes_numero` (`numero_lote`,`id_producto`,`id_proveedor`),
  KEY `fk_lotes_almacen` (`id_almacen`),
  KEY `fk_lotes_proveedor` (`id_proveedor`),
  KEY `fk_lotes_importacion` (`id_importacion`),
  KEY `ix_lotes_producto_almacen` (`id_producto`,`id_almacen`),
  KEY `ix_lotes_vencimiento` (`fecha_vencimiento`),
  KEY `ix_lotes_estado` (`estado`),
  CONSTRAINT `fk_lotes_almacen` FOREIGN KEY (`id_almacen`) REFERENCES `almacenes` (`id_almacen`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_lotes_importacion` FOREIGN KEY (`id_importacion`) REFERENCES `importaciones` (`id_importacion`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_lotes_producto` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_lotes_proveedor` FOREIGN KEY (`id_proveedor`) REFERENCES `proveedores` (`id_proveedor`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_lotes_cant_actual` CHECK ((`cantidad_actual` >= 0)),
  CONSTRAINT `chk_lotes_cant_inicial` CHECK ((`cantidad_inicial` > 0)),
  CONSTRAINT `chk_lotes_vencimiento` CHECK (((`fecha_vencimiento` is null) or (`fecha_vencimiento` > `fecha_ingreso`)))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `lotes`
--

LOCK TABLES `lotes` WRITE;
/*!40000 ALTER TABLE `lotes` DISABLE KEYS */;
INSERT INTO `lotes` VALUES (1,'LOTE-AUD-2026-01',1,1,1,1,'2026-07-28',NULL,500.000,998.000,'ACTIVO'),(2,'LOTE-PAR-2026-01',2,1,1,1,'2026-07-28',NULL,200.000,389.000,'ACTIVO'),(3,'LOTE-HTA-2026-01',3,1,1,1,'2026-07-28',NULL,100.000,198.000,'ACTIVO'),(4,'LOTE-ABR-2026-01',5,1,3,NULL,'2026-08-01','2027-08-01',300.000,580.000,'ACTIVO');
/*!40000 ALTER TABLE `lotes` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:17

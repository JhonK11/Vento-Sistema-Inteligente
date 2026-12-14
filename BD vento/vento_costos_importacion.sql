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
-- Table structure for table `costos_importacion`
--

DROP TABLE IF EXISTS `costos_importacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `costos_importacion` (
  `id_costo_importacion` bigint unsigned NOT NULL AUTO_INCREMENT,
  `id_importacion` bigint unsigned NOT NULL,
  `id_importacion_detalle` bigint unsigned DEFAULT NULL COMMENT 'Solo aplica cuando metodo_distribucion = MANUAL: asigna el costo a una única línea en vez de prorratearlo',
  `concepto` enum('FLETE','SEGURO','ADUANA','IMPUESTOS','GASTOS_PORTUARIOS','TRANSPORTE_INTERNO','OTROS') COLLATE utf8mb4_unicode_ci NOT NULL,
  `monto` decimal(14,2) NOT NULL,
  `moneda` char(3) COLLATE utf8mb4_unicode_ci NOT NULL,
  `metodo_distribucion` enum('VALOR','PESO','VOLUMEN','MANUAL') COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id_costo_importacion`),
  KEY `fk_costoimp_impdet` (`id_importacion_detalle`),
  KEY `ix_costoimp_importacion` (`id_importacion`),
  CONSTRAINT `fk_costoimp_impdet` FOREIGN KEY (`id_importacion_detalle`) REFERENCES `importaciones_detalle` (`id_importacion_detalle`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_costoimp_importacion` FOREIGN KEY (`id_importacion`) REFERENCES `importaciones` (`id_importacion`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_costoimp_monto` CHECK ((`monto` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `costos_importacion`
--

LOCK TABLES `costos_importacion` WRITE;
/*!40000 ALTER TABLE `costos_importacion` DISABLE KEYS */;
INSERT INTO `costos_importacion` VALUES (1,1,NULL,'FLETE',2400.00,'USD','VOLUMEN'),(2,1,NULL,'SEGURO',180.00,'USD','VALOR'),(3,1,NULL,'ADUANA',950.00,'USD','VALOR'),(4,1,3,'GASTOS_PORTUARIOS',120.00,'USD','MANUAL');
/*!40000 ALTER TABLE `costos_importacion` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:19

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
-- Table structure for table `clasificacion_abc`
--

DROP TABLE IF EXISTS `clasificacion_abc`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `clasificacion_abc` (
  `id_clasificacion_abc` bigint unsigned NOT NULL AUTO_INCREMENT,
  `id_producto` bigint unsigned NOT NULL,
  `id_parametro_abc` bigint unsigned NOT NULL,
  `periodo_inicio` date NOT NULL,
  `periodo_fin` date NOT NULL,
  `valor_consumo` decimal(16,2) NOT NULL,
  `porcentaje_acumulado` decimal(6,3) NOT NULL,
  `categoria` enum('A','B','C') COLLATE utf8mb4_unicode_ci NOT NULL,
  `fecha_calculo` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_clasificacion_abc`),
  KEY `fk_abc_parametro` (`id_parametro_abc`),
  KEY `ix_abc_producto_periodo` (`id_producto`,`periodo_inicio`,`periodo_fin`),
  KEY `ix_abc_categoria` (`categoria`),
  CONSTRAINT `fk_abc_parametro` FOREIGN KEY (`id_parametro_abc`) REFERENCES `parametros_abc` (`id_parametro_abc`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_abc_producto` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `clasificacion_abc`
--

LOCK TABLES `clasificacion_abc` WRITE;
/*!40000 ALTER TABLE `clasificacion_abc` DISABLE KEYS */;
INSERT INTO `clasificacion_abc` VALUES (1,2,1,'2026-08-24','2026-09-23',799.00,40.425,'A','2026-09-23 11:48:27'),(2,5,1,'2026-08-24','2026-09-23',498.00,65.621,'A','2026-09-23 11:48:27'),(3,3,1,'2026-08-24','2026-09-23',379.80,84.837,'B','2026-09-23 11:48:27'),(4,4,1,'2026-08-24','2026-09-23',180.00,93.944,'C','2026-09-23 11:48:27'),(5,1,1,'2026-08-24','2026-09-23',119.70,100.000,'C','2026-09-23 11:48:27');
/*!40000 ALTER TABLE `clasificacion_abc` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:22

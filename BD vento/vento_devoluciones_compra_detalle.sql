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
-- Table structure for table `devoluciones_compra_detalle`
--

DROP TABLE IF EXISTS `devoluciones_compra_detalle`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `devoluciones_compra_detalle` (
  `id_devolucion_compra_detalle` bigint unsigned NOT NULL AUTO_INCREMENT,
  `id_devolucion_compra` bigint unsigned NOT NULL,
  `id_compra_detalle` bigint unsigned NOT NULL,
  `cantidad` decimal(14,3) NOT NULL,
  PRIMARY KEY (`id_devolucion_compra_detalle`),
  KEY `fk_devcompradet_dev` (`id_devolucion_compra`),
  KEY `fk_devcompradet_compdet` (`id_compra_detalle`),
  CONSTRAINT `fk_devcompradet_compdet` FOREIGN KEY (`id_compra_detalle`) REFERENCES `compras_detalle` (`id_compra_detalle`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_devcompradet_dev` FOREIGN KEY (`id_devolucion_compra`) REFERENCES `devoluciones_compra` (`id_devolucion_compra`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_devcompradet_cantidad` CHECK ((`cantidad` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `devoluciones_compra_detalle`
--

LOCK TABLES `devoluciones_compra_detalle` WRITE;
/*!40000 ALTER TABLE `devoluciones_compra_detalle` DISABLE KEYS */;
/*!40000 ALTER TABLE `devoluciones_compra_detalle` ENABLE KEYS */;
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

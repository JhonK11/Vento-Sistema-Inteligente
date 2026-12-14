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
-- Table structure for table `inventario_historico_diario`
--

DROP TABLE IF EXISTS `inventario_historico_diario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventario_historico_diario` (
  `id_producto` bigint unsigned NOT NULL,
  `id_almacen` bigint unsigned NOT NULL,
  `fecha` date NOT NULL,
  `stock_inicial` decimal(14,3) NOT NULL,
  `stock_final` decimal(14,3) NOT NULL,
  `unidades_vendidas` decimal(14,3) NOT NULL DEFAULT '0.000',
  `unidades_compradas` decimal(14,3) NOT NULL DEFAULT '0.000',
  `unidades_devueltas` decimal(14,3) NOT NULL DEFAULT '0.000',
  `unidades_merma` decimal(14,3) NOT NULL DEFAULT '0.000',
  `dias_stockout` tinyint(1) NOT NULL DEFAULT '0',
  `precio_venta_promedio` decimal(14,4) DEFAULT NULL,
  `costo_promedio` decimal(14,4) DEFAULT NULL,
  `demanda_observada` decimal(14,3) NOT NULL DEFAULT '0.000',
  `demanda_censurada` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`id_producto`,`id_almacen`,`fecha`),
  KEY `fk_histdiario_almacen` (`id_almacen`),
  KEY `ix_histdiario_fecha` (`fecha`),
  CONSTRAINT `fk_histdiario_almacen` FOREIGN KEY (`id_almacen`) REFERENCES `almacenes` (`id_almacen`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_histdiario_producto` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventario_historico_diario`
--

LOCK TABLES `inventario_historico_diario` WRITE;
/*!40000 ALTER TABLE `inventario_historico_diario` DISABLE KEYS */;
INSERT INTO `inventario_historico_diario` VALUES (1,1,'2026-09-23',0.000,398.000,3.000,500.000,1.000,0.000,0,39.9000,31.5967,3.000,0),(1,2,'2026-09-23',0.000,100.000,0.000,0.000,0.000,0.000,0,NULL,31.5967,0.000,0),(2,1,'2026-09-23',0.000,189.000,10.000,200.000,0.000,1.000,0,79.9000,66.3900,10.000,0),(3,1,'2026-09-23',0.000,98.000,2.000,100.000,0.000,0.000,0,189.9000,166.6164,2.000,0),(4,1,'2026-09-23',0.000,76.000,4.000,80.000,0.000,0.000,0,45.0000,22.0000,4.000,0),(5,1,'2026-09-23',0.000,230.000,20.000,300.000,0.000,0.000,0,24.9000,18.5000,20.000,0),(5,2,'2026-09-23',0.000,50.000,0.000,0.000,0.000,0.000,0,NULL,18.5000,0.000,0);
/*!40000 ALTER TABLE `inventario_historico_diario` ENABLE KEYS */;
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

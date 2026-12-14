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
-- Table structure for table `compras`
--

DROP TABLE IF EXISTS `compras`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `compras` (
  `id_compra` bigint unsigned NOT NULL AUTO_INCREMENT,
  `numero_compra` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `id_proveedor` bigint unsigned NOT NULL,
  `id_importacion` bigint unsigned DEFAULT NULL,
  `id_usuario` bigint unsigned NOT NULL,
  `id_almacen_destino` bigint unsigned NOT NULL,
  `fecha` datetime NOT NULL,
  `moneda` char(3) COLLATE utf8mb4_unicode_ci NOT NULL,
  `tipo_cambio` decimal(10,5) NOT NULL,
  `subtotal` decimal(14,2) NOT NULL,
  `descuento` decimal(14,2) NOT NULL DEFAULT '0.00',
  `impuesto` decimal(14,2) NOT NULL DEFAULT '0.00',
  `total` decimal(14,2) NOT NULL,
  `estado` enum('PENDIENTE','RECIBIDA','ANULADA') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'PENDIENTE',
  PRIMARY KEY (`id_compra`),
  UNIQUE KEY `uq_compras_numero` (`numero_compra`),
  KEY `fk_compras_importacion` (`id_importacion`),
  KEY `fk_compras_usuario` (`id_usuario`),
  KEY `fk_compras_almacen` (`id_almacen_destino`),
  KEY `ix_compras_proveedor` (`id_proveedor`),
  KEY `ix_compras_fecha` (`fecha`),
  KEY `ix_compras_estado` (`estado`),
  CONSTRAINT `fk_compras_almacen` FOREIGN KEY (`id_almacen_destino`) REFERENCES `almacenes` (`id_almacen`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_compras_importacion` FOREIGN KEY (`id_importacion`) REFERENCES `importaciones` (`id_importacion`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_compras_proveedor` FOREIGN KEY (`id_proveedor`) REFERENCES `proveedores` (`id_proveedor`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_compras_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_compras_descuento` CHECK ((`descuento` >= 0)),
  CONSTRAINT `chk_compras_impuesto` CHECK ((`impuesto` >= 0)),
  CONSTRAINT `chk_compras_subtotal` CHECK ((`subtotal` >= 0)),
  CONSTRAINT `chk_compras_tc` CHECK ((`tipo_cambio` > 0)),
  CONSTRAINT `chk_compras_total` CHECK ((`total` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `compras`
--

LOCK TABLES `compras` WRITE;
/*!40000 ALTER TABLE `compras` DISABLE KEYS */;
INSERT INTO `compras` VALUES (1,'CMP-2026-001',1,1,2,1,'2026-09-23 11:48:27','USD',3.78000,45737.99,0.00,0.00,45737.99,'RECIBIDA'),(2,'CMP-2026-002',2,NULL,2,1,'2026-09-23 11:48:27','PEN',1.00000,1760.00,0.00,0.00,1760.00,'RECIBIDA'),(3,'CMP-2026-003',3,NULL,2,1,'2026-09-23 11:48:27','PEN',1.00000,5550.00,0.00,0.00,5550.00,'RECIBIDA'),(4,'PO-2026-001',2,NULL,1,2,'2026-10-01 16:34:24','PEN',1.00000,2200.00,0.00,0.00,2200.00,'RECIBIDA');
/*!40000 ALTER TABLE `compras` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-09 13:09:16

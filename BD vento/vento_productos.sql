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
-- Table structure for table `productos`
--

DROP TABLE IF EXISTS `productos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `productos` (
  `id_producto` bigint unsigned NOT NULL AUTO_INCREMENT,
  `sku` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `codigo_barras` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `nombre` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` text COLLATE utf8mb4_unicode_ci,
  `id_categoria` bigint unsigned NOT NULL,
  `id_marca` bigint unsigned DEFAULT NULL,
  `modelo` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `id_unidad` bigint unsigned NOT NULL,
  `costo_promedio_pen` decimal(14,4) NOT NULL DEFAULT '0.0000',
  `peso_kg` decimal(10,3) DEFAULT NULL,
  `volumen_m3` decimal(10,4) DEFAULT NULL,
  `requiere_lote` tinyint(1) NOT NULL DEFAULT '0',
  `requiere_vencimiento` tinyint(1) NOT NULL DEFAULT '0',
  `estado` enum('ACTIVO','DESCONTINUADO','SUSPENDIDO') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'ACTIVO',
  `fecha_creacion` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `fecha_actualizacion` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
  `activo` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`id_producto`),
  UNIQUE KEY `uq_productos_sku` (`sku`),
  UNIQUE KEY `uq_productos_codigo_barras` (`codigo_barras`),
  KEY `fk_productos_categoria` (`id_categoria`),
  KEY `fk_productos_marca` (`id_marca`),
  KEY `fk_productos_unidad` (`id_unidad`),
  CONSTRAINT `fk_productos_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `categorias` (`id_categoria`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_productos_marca` FOREIGN KEY (`id_marca`) REFERENCES `marcas` (`id_marca`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_productos_unidad` FOREIGN KEY (`id_unidad`) REFERENCES `unidades_medida` (`id_unidad`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `chk_productos_peso` CHECK (((`peso_kg` is null) or (`peso_kg` >= 0))),
  CONSTRAINT `chk_productos_vencimiento` CHECK (((`requiere_vencimiento` = 0) or (`requiere_lote` = 1))),
  CONSTRAINT `chk_productos_volumen` CHECK (((`volumen_m3` is null) or (`volumen_m3` >= 0)))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `productos`
--

LOCK TABLES `productos` WRITE;
/*!40000 ALTER TABLE `productos` DISABLE KEYS */;
INSERT INTO `productos` VALUES (1,'AUD-001','7750000000011','Audífonos Bluetooth SoundMax X1',NULL,8,1,NULL,1,0.0000,0.150,0.0008,1,0,'ACTIVO','2026-09-23 11:48:27',NULL,1),(2,'PAR-002','7750000000028','Parlante Bluetooth SoundMax P20',NULL,9,1,NULL,1,0.0000,0.650,0.0032,1,0,'ACTIVO','2026-09-23 11:48:27',NULL,1),(3,'HTA-003','7750000000035','Taladro Percutor ProTool 650W',NULL,7,2,NULL,1,0.0000,1.800,0.0090,1,0,'ACTIVO','2026-09-23 11:48:27',NULL,1),(4,'HTA-004','7750000000042','Juego de Destornilladores CasaFuerte (6 pzs)',NULL,6,3,NULL,1,0.0000,0.400,0.0015,0,0,'ACTIVO','2026-09-23 11:48:27',NULL,1),(5,'ABR-005','7750000000059','Arroz Extra NutriPro 5kg',NULL,3,4,NULL,2,0.0000,5.000,0.0060,1,1,'ACTIVO','2026-09-23 11:48:27',NULL,1);
/*!40000 ALTER TABLE `productos` ENABLE KEYS */;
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

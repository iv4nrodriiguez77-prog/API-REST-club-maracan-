-- ============================================================
--  Club Maracana - Script de base de datos
--  Ejecutar en MySQL con: source maracana_db.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS MARACANA_WEB
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_spanish_ci;

USE MARACANA_WEB;

-- ============================================================
--  TABLAS (en orden para respetar FKs)
-- ============================================================

CREATE TABLE IF NOT EXISTS usuarios (
    idUsuario   INT          NOT NULL AUTO_INCREMENT,
    nombre      VARCHAR(100),
    correo      VARCHAR(100) UNIQUE,
    contrasena  VARCHAR(100),
    status      VARCHAR(15)  DEFAULT 'Activo',
    rol         VARCHAR(20)  DEFAULT 'cliente',
    PRIMARY KEY (idUsuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS canchas (
    id_cancha   INT         NOT NULL AUTO_INCREMENT,
    nombre      VARCHAR(50) NOT NULL,
    precio_hora FLOAT       NOT NULL,
    PRIMARY KEY (id_cancha)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS equipos_torneo (
    id_equipos_torneo INT          NOT NULL AUTO_INCREMENT,
    nombreEquipo      VARCHAR(100),
    nombre            VARCHAR(100),
    cantidadJugadores INT,
    telefono          VARCHAR(30),
    status            VARCHAR(15)  DEFAULT 'Activo',
    escudo            VARCHAR(255) NOT NULL,
    PRIMARY KEY (id_equipos_torneo)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS reservas_cancha (
    id_reservas_cancha INT         NOT NULL AUTO_INCREMENT,
    nombre             VARCHAR(100),
    fecha              DATE,
    hora               TIME,
    duracion_horas     INT,
    telefono           VARCHAR(30),
    status             VARCHAR(15) DEFAULT 'Activo',
    idUsuario          INT,
    id_cancha          INT,
    PRIMARY KEY (id_reservas_cancha),
    CONSTRAINT fk_reserva_usuario FOREIGN KEY (idUsuario)  REFERENCES usuarios (idUsuario),
    CONSTRAINT fk_reserva_cancha  FOREIGN KEY (id_cancha)  REFERENCES canchas  (id_cancha)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pagos (
    id_pago             INT         NOT NULL AUTO_INCREMENT,
    id_reservas_cancha  INT         NOT NULL,
    monto               FLOAT       NOT NULL,
    metodo_pago         VARCHAR(20) NOT NULL,
    estatus_pago        VARCHAR(20) NOT NULL,
    referencia_segura   VARCHAR(100),
    fecha_pago          DATETIME,
    PRIMARY KEY (id_pago),
    CONSTRAINT fk_pago_reserva FOREIGN KEY (id_reservas_cancha) REFERENCES reservas_cancha (id_reservas_cancha)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS eventos (
    id_evento     INT          NOT NULL AUTO_INCREMENT,
    nombre_evento VARCHAR(100) NOT NULL,
    descripcion   TEXT,
    fecha_inicio  DATETIME     NOT NULL,
    fecha_fin     DATETIME     NOT NULL,
    organizador   VARCHAR(100),
    id_cancha     INT,
    PRIMARY KEY (id_evento),
    CONSTRAINT fk_evento_cancha FOREIGN KEY (id_cancha) REFERENCES canchas (id_cancha)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS inscripciones_eventos (
    id_inscripcion    INT      NOT NULL AUTO_INCREMENT,
    id_evento         INT      NOT NULL,
    id_equipos_torneo INT      NOT NULL,
    fecha_inscripcion DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_inscripcion),
    CONSTRAINT fk_inscripcion_evento FOREIGN KEY (id_evento)         REFERENCES eventos       (id_evento),
    CONSTRAINT fk_inscripcion_equipo FOREIGN KEY (id_equipos_torneo) REFERENCES equipos_torneo(id_equipos_torneo)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS arbitros (
    idArbitro     INT         NOT NULL AUTO_INCREMENT,
    nombre        VARCHAR(100) NOT NULL,
    apellido      VARCHAR(100) NOT NULL,
    telefono      VARCHAR(30),
    correo        VARCHAR(100),
    categoria     VARCHAR(50)  NOT NULL,
    disponibilidad VARCHAR(20) DEFAULT 'Disponible',
    status        VARCHAR(15)  DEFAULT 'Activo',
    PRIMARY KEY (idArbitro)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS arbitros_eventos (
    id          INT NOT NULL AUTO_INCREMENT,
    id_arbitro  INT NOT NULL,
    id_evento   INT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_arb_ev_arbitro FOREIGN KEY (id_arbitro) REFERENCES arbitros (idArbitro),
    CONSTRAINT fk_arb_ev_evento  FOREIGN KEY (id_evento)  REFERENCES eventos  (id_evento)
) ENGINE=InnoDB;

-- ============================================================
--  DATOS DE PRUEBA
-- ============================================================

-- Usuarios (contraseñas en texto plano, igual que el código)
INSERT INTO usuarios (nombre, correo, contrasena, rol) VALUES
    ('Administrador', 'admin@maracana.com', 'admin123', 'administrador'),
    ('Juan Pérez',    'juan@correo.com',    'cliente123', 'cliente'),
    ('María López',   'maria@correo.com',   'cliente123', 'cliente');

-- Canchas
INSERT INTO canchas (nombre, precio_hora) VALUES
    ('Cancha 1 - Pasto Natural',   350.00),
    ('Cancha 2 - Pasto Sintético', 300.00),
    ('Cancha 3 - Techada',         400.00),
    ('Cancha 4 - Futbol 7',        250.00),
    ('Cancha 5 - Futbol Rápido',   200.00);

-- Equipos de ejemplo
INSERT INTO equipos_torneo (nombreEquipo, nombre, cantidadJugadores, telefono, escudo) VALUES
    ('Pumas de la UNAM',   'Carlos Ramírez',  11, '4441234567', 'Pumas_de_la_UNAM.png'),
    ('Cerveceros FC',      'Luis Hernández',  11, '4449876543', 'cerveceros_fc.png'),
    ('Taxistas FC',        'Pedro Gómez',     11, '4445551234', 'taxistas_fc.jpg'),
    ('Lecheros FC',        'Andrés Torres',   11, '4443334444', 'Lecheros_FC.png'),
    ('Pajeros FC',         'Roberto Díaz',    11, '4442223333', 'pajeros_fc.png');

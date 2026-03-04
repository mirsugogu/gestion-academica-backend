-- Creación de la base de datos
CREATE DATABASE IF NOT EXISTS gestion_academica;
USE gestion_academica;

-- 1. Tabla de Asignaturas
CREATE TABLE asignaturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL
);

-- 2. Tabla de Evaluaciones [cite: 27, 28]
-- Cada asignatura tiene varias evaluaciones cuyo porcentaje debe sumar 100% [cite: 31]
CREATE TABLE evaluaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    asignatura_id INT NOT NULL,
    nombre VARCHAR(100) NOT NULL, -- Ej: "Examen Parcial", "Práctica 1" [cite: 29]
    porcentaje DECIMAL(5,2) NOT NULL, -- Ej: 40.00 [cite: 30]
    FOREIGN KEY (asignatura_id) REFERENCES asignaturas(id) ON DELETE CASCADE
);

-- 3. Tabla de Alumnos [cite: 33]
CREATE TABLE alumnos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL -- [cite: 34]
);

-- 4. Tabla de Matriculaciones (Relación N:M entre Alumnos y Asignaturas) 
CREATE TABLE matriculas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alumno_id INT NOT NULL,
    asignatura_id INT NOT NULL,
    FOREIGN KEY (alumno_id) REFERENCES alumnos(id) ON DELETE CASCADE,
    FOREIGN KEY (asignatura_id) REFERENCES asignaturas(id) ON DELETE CASCADE
);

-- 5. Tabla de Notas [cite: 36, 39]
-- Registra la nota de un alumno para una evaluación específica [cite: 38]
CREATE TABLE notas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alumno_id INT NOT NULL,
    evaluacion_id INT NOT NULL,
    calificacion DECIMAL(4,2) DEFAULT 0.00,
    UNIQUE(alumno_id, evaluacion_id), -- Un alumno solo tiene una nota por evaluación
    FOREIGN KEY (alumno_id) REFERENCES alumnos(id) ON DELETE CASCADE,
    FOREIGN KEY (evaluacion_id) REFERENCES evaluaciones(id) ON DELETE CASCADE
);
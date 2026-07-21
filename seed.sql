INSERT OR IGNORE INTO roles (id, name) VALUES 
(1, 'administrador'),
(2, 'reclutador'),
(3, 'cliente'),
(4, 'estudiante'),
(5, 'general');

INSERT INTO permissions (role_id, resource, access_level) VALUES
-- Administrador
(1, 'perfil', 'FULL'), (1, 'certificaciones', 'FULL'), (1, 'proyectos', 'FULL'), (1, 'datos_sensibles', 'NONE'),
-- Reclutador
(2, 'perfil', 'FULL'), (2, 'certificaciones', 'FULL'), (2, 'proyectos', 'FULL'), (2, 'datos_sensibles', 'NONE'),
-- Cliente
(3, 'perfil', 'FULL'), (3, 'certificaciones', 'PARTIAL'), (3, 'proyectos', 'FULL'), (3, 'datos_sensibles', 'NONE'),
-- Estudiante
(4, 'perfil', 'FULL'), (4, 'certificaciones', 'PARTIAL'), (4, 'proyectos', 'PARTIAL'), (4, 'datos_sensibles', 'NONE'),
-- General
(5, 'perfil', 'FULL'), (5, 'certificaciones', 'PARTIAL'), (5, 'proyectos', 'PARTIAL'), (5, 'datos_sensibles', 'NONE');
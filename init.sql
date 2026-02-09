-- Дополнительные настройки PostgreSQL
ALTER DATABASE contact_parser SET timezone TO 'Europe/Moscow';
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
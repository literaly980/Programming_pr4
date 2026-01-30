-- SQL скрипт для настройки базы данных PostgreSQL
-- Практическая работа №4: Лужи после дождя

-- Создание базы данных (если нужно)
-- CREATE DATABASE water_trapping;

-- Подключение к базе данных
-- \c water_trapping;

-- Создание таблицы elevation
CREATE TABLE IF NOT EXISTS elevation(
    x integer PRIMARY KEY, -- координата x
    h integer CHECK (h BETWEEN 0 AND 10) -- высота
);

-- Пример данных для тестирования
INSERT INTO elevation VALUES (-5,1), (-3,2), (-2,3), (-1,1), (1,2);

-- Запрос для просмотра всех данных
SELECT * FROM elevation ORDER BY x;

-- Запрос для очистки таблицы
-- DELETE FROM elevation;

-- Запрос для удаления таблицы
-- DROP TABLE elevation;

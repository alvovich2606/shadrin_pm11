-- Таблица гостей
CREATE TABLE IF NOT EXISTS гости (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    фамилия TEXT NOT NULL,
    имя TEXT NOT NULL,
    отчество TEXT,
    телефон TEXT NOT NULL,
    email TEXT
);

-- Таблица столиков
CREATE TABLE IF NOT EXISTS столики (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    номер TEXT NOT NULL UNIQUE,
    количество_мест INTEGER NOT NULL,
    расположение TEXT NOT NULL CHECK (расположение IN ('зал', 'терраса'))
);

-- Таблица статусов бронирований
CREATE TABLE IF NOT EXISTS статусы_бронирования (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    название TEXT NOT NULL UNIQUE
);

-- Таблица бронирований
CREATE TABLE IF NOT EXISTS бронирования (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    дата_время DATETIME NOT NULL,
    количество_гостей INTEGER NOT NULL,
    id_гостя INTEGER NOT NULL,
    id_столика INTEGER NOT NULL,
    id_статуса INTEGER NOT NULL DEFAULT 1,
    комментарий TEXT,
    FOREIGN KEY (id_гостя) REFERENCES гости(id) ON DELETE CASCADE,
    FOREIGN KEY (id_столика) REFERENCES столики(id),
    FOREIGN KEY (id_статуса) REFERENCES статусы_бронирования(id)
);

-- Таблица позиций меню
CREATE TABLE IF NOT EXISTS позиции_меню (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    название TEXT NOT NULL,
    цена DECIMAL(10,2) NOT NULL,
    категория TEXT NOT NULL CHECK (категория IN ('горячее', 'салат', 'напиток', 'десерт'))
);

-- Таблица статусов заказов
CREATE TABLE IF NOT EXISTS статусы_заказов (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    название TEXT NOT NULL UNIQUE
);

-- Таблица заказов
CREATE TABLE IF NOT EXISTS заказы (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    дата_время DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_гостя INTEGER NOT NULL,
    id_столика INTEGER NOT NULL,
    id_статуса INTEGER NOT NULL DEFAULT 1,
    комментарий TEXT,
    FOREIGN KEY (id_гостя) REFERENCES гости(id) ON DELETE CASCADE,
    FOREIGN KEY (id_столика) REFERENCES столики(id),
    FOREIGN KEY (id_статуса) REFERENCES статусы_заказов(id)
);

-- Таблица состава заказа
CREATE TABLE IF NOT EXISTS состав_заказа (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_заказа INTEGER NOT NULL,
    id_позиции INTEGER NOT NULL,
    количество INTEGER NOT NULL DEFAULT 1,
    цена_на_момент DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (id_заказа) REFERENCES заказы(id) ON DELETE CASCADE,
    FOREIGN KEY (id_позиции) REFERENCES позиции_меню(id)
);

-- Начальные данные: статусы бронирований
INSERT OR IGNORE INTO статусы_бронирования (название) VALUES ('Новое');
INSERT OR IGNORE INTO статусы_бронирования (название) VALUES ('Подтверждено');
INSERT OR IGNORE INTO статусы_бронирования (название) VALUES ('Отменено');
INSERT OR IGNORE INTO статусы_бронирования (название) VALUES ('Завершено');

-- Начальные данные: статусы заказов
INSERT OR IGNORE INTO статусы_заказов (название) VALUES ('Активен');
INSERT OR IGNORE INTO статусы_заказов (название) VALUES ('Закрыт');
INSERT OR IGNORE INTO статусы_заказов (название) VALUES ('Отменён');
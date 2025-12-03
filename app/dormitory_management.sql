DROP DATABASE dormitory_management;
CREATE DATABASE dormitory_management;
USE dormitory_management;

CREATE TABLE account
(
  account_id INT AUTO_INCREMENT,
  username VARCHAR(100) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  fullname VARCHAR(50) NOT NULL,
  phone CHAR(10) NOT NULL,
  PRIMARY KEY (account_id)
);

CREATE TABLE manager
(
  account_id INT NOT NULL,
  area_in_charge CHAR(1) NOT NULL,
  PRIMARY KEY (account_id),
  FOREIGN KEY (account_id) REFERENCES account(account_id)
);

CREATE TABLE student
(
  account_id INT NOT NULL,
  email VARCHAR(255) NOT NULL,
  gender ENUM('male','female') NOT NULL,
  balance FLOAT NOT NULL,
  PRIMARY KEY (account_id),
  FOREIGN KEY (account_id) REFERENCES account(account_id)
);

CREATE TABLE rooms
(
  room_id CHAR(4) NOT NULL,
  room_type VARCHAR(10) NOT NULL,
  price_per_month FLOAT NOT NULL,
  max_people INT NOT NULL,
  current_people INT NOT NULL,
  PRIMARY KEY (room_id)
);

CREATE TABLE rental_information
(
  account_id INT NOT NULL,
  room_id CHAR(5) NOT NULL,
  room_rental_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (account_id),
  FOREIGN KEY (room_id) REFERENCES rooms(room_id),
  FOREIGN KEY (account_id) REFERENCES student(account_id)
);

CREATE TABLE utility
(
  year INT NOT NULL,
  month INT NOT NULL,
  room_id CHAR(5) NOT NULL,
  num_electricity_old INT NOT NULL,
  num_electricity_new INT NOT NULL,
  num_water_old INT NOT NULL,
  num_water_new INT NOT NULL,
  PRIMARY KEY (year, month, room_id),
  FOREIGN KEY (room_id) REFERENCES rooms(room_id)
);

-- Insert
INSERT INTO account (username, password_hash, fullname, phone) VALUES
('manager01', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Nguyen Van A', '0912345678'),
('student01', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Tran Thi B', '0987654321'),
('student02', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Le Van C', '0978123456'),
('student03', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Pham Thi D', '0909999999'),
('manager02', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Do Van E', '0933333333');

INSERT INTO manager (account_id, area_in_charge) VALUES
(1, 'A'),
(5, 'B');

INSERT INTO student (account_id, email, gender, balance) VALUES
(2, 'student01@gmail.com', 'female', 1500000),
(3, 'student02@gmail.com', 'male', 800000),
(4, 'student03@gmail.com', 'female', 500000);

INSERT INTO rooms (room_id, room_type, price_per_month, max_people, current_people) VALUES
('A101', 'single', 1200000, 1, 0),
('A102', 'double', 900000, 2, 2),
('B201', 'double', 950000, 2, 1),
('B202', 'single', 1300000, 1, 0);

INSERT INTO rental_information (account_id, room_id, room_rental_date) VALUES
(2, 'A102', '2025-02-10 08:00:00'),
(3, 'A102', '2025-02-10 09:00:00'),
(4, 'B201', '2025-03-10 10:30:00');

INSERT INTO utility (year, month, room_id, num_electricity_old, num_electricity_new, num_water_old, num_water_new) VALUES
(2025, 10, 'A101', 0, 0, 0, 0),
(2025, 10, 'A102', 200, 250, 100, 120),
(2025, 10, 'B201', 150, 180, 70, 80),
(2025, 10, 'B202', 0, 0, 0, 0);

-- Views
CREATE VIEW view_account AS
SELECT
    account_id,
    username,
    fullname,
    phone
FROM account;

CREATE VIEW view_manager AS
SELECT
    m.account_id,
    a.fullname,
    a.phone,
    m.area_in_charge
FROM manager m
JOIN account a ON m.account_id = a.account_id;

CREATE VIEW view_student AS
SELECT
    s.account_id,
    a.fullname,
    a.phone,
    s.email,
    s.gender,
    s.balance
FROM student s
JOIN account a ON s.account_id = a.account_id;

CREATE VIEW view_rooms AS
SELECT
    room_id,
    room_type,
    price_per_month,
    max_people,
    current_people
FROM rooms;

CREATE VIEW view_rental_information AS
SELECT
    ri.account_id,
    a.fullname AS student_name,
    s.email,
    r.room_id,
    r.price_per_month,
    ri.room_rental_date
FROM rental_information ri
JOIN student s ON ri.account_id = s.account_id
JOIN account a ON s.account_id = a.account_id
JOIN rooms r ON ri.room_id = r.room_id;

CREATE VIEW view_utility AS
SELECT
    year,
    month,
    room_id,
    num_electricity_old,
    num_electricity_new,
    num_water_old,
    num_water_new
FROM utility;


CREATE VIEW view_information AS
SELECT
    r.room_id,
    r.price_per_month,
    r.max_people,
    r.current_people,
    a.account_id,
    a.fullname,
    a.phone,
    s.email,
    s.gender,
    ri.room_rental_date,
    mng.fullname AS manager_name,
    mng.phone AS manager_phone
FROM rooms r
LEFT JOIN rental_information ri ON r.room_id = ri.room_id
LEFT JOIN student s ON ri.account_id = s.account_id
LEFT JOIN account a ON s.account_id = a.account_id
LEFT JOIN manager m ON LEFT(r.room_id, 1) = m.area_in_charge
LEFT JOIN account mng ON m.account_id = mng.account_id;

-- view_account,  view_manager, view_student, view_rooms, view_rental_information, view_utility, view_information
SELECT * FROM view_information

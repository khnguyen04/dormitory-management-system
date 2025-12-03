-- DROP DATABASE dormitory_management;
CREATE DATABASE dormitory_management;
USE dormitory_management;

CREATE TABLE account
(
  account_id INT AUTO_INCREMENT,
  username VARCHAR(100) NOT NULL,
  password_hash  VARCHAR(255) NOT NULL,
  fullname VARCHAR(50) NOT NULL,
  phone CHAR(10) NOT NULL,
  email VARCHAR(255) NOT NULL,
  role ENUM('manager','student') DEFAULT 'student',
  disabled BOOLEAN DEFAULT FALSE,
  PRIMARY KEY (account_id)
);

CREATE TABLE student
(
  account_id INT NOT NULL,
  class_name VARCHAR(10) NOT NULL,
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
  max_people INT  NULL,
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
  num_electricity_old FLOAT NOT NULL,
  num_electricity_new FLOAT NOT NULL,
  num_water_old FLOAT NOT NULL,
  num_water_new FLOAT NOT NULL, 
  PRIMARY KEY (year, month, room_id),
  FOREIGN KEY (room_id) REFERENCES rooms(room_id)
);

CREATE TABLE fee
(
  room_id CHAR(5) NOT NULL,
  year INT NOT NULL,
  month INT NOT NULL,
  room_fee FLOAT NOT NULL,
  electricity_fee FLOAT NOT NULL,
  water_fee FLOAT NOT NULL,
  total_fee FLOAT NOT NULL,
  is_paid BOOLEAN DEFAULT FALSE,
  PRIMARY KEY (room_id, year, month),
  FOREIGN KEY (room_id) REFERENCES rooms(room_id)
);

-- Insert
INSERT INTO account (username, password_hash, fullname, phone, email, role) VALUES
('manager01', '$argon2id$v=19$m=65536,t=3,p=4$vcWtOGtYYJ1BM8Zr9JzF5w$iPrgEyWtPjL9nwLEBZ0bz3fH2TQ5gylJVNswuND9h/c', 'Nguyen Van A', '0912345678', 'manager01@gmail.com', 'manager'),
('manager02', '$argon2id$v=19$m=65536,t=3,p=4$vcWtOGtYYJ1BM8Zr9JzF5w$iPrgEyWtPjL9nwLEBZ0bz3fH2TQ5gylJVNswuND9h/c', 'Do Van E', '0933333333', 'manager02@gmail.com', 'manager'),

('student01', '$argon2id$v=19$m=65536,t=3,p=4$vcWtOGtYYJ1BM8Zr9JzF5w$iPrgEyWtPjL9nwLEBZ0bz3fH2TQ5gylJVNswuND9h/c', 'Tran Thi B', '0987654321', 'student01@gmail.com', 'student'),
('student02', '$argon2id$v=19$m=65536,t=3,p=4$vcWtOGtYYJ1BM8Zr9JzF5w$iPrgEyWtPjL9nwLEBZ0bz3fH2TQ5gylJVNswuND9h/c', 'Le Van C', '0978123456', 'student02@gmail.com', 'student'),
('student03', '$argon2id$v=19$m=65536,t=3,p=4$vcWtOGtYYJ1BM8Zr9JzF5w$iPrgEyWtPjL9nwLEBZ0bz3fH2TQ5gylJVNswuND9h/c', 'Pham Thi D', '0909999999', 'student03@gmail.com', 'student');


INSERT INTO student (account_id, class_name, gender, balance) VALUES
(3, '20h50301', 'female', 1500000),
(4, '20h50301', 'male', 800000),
(5, '20h50302', 'female', 500000);

INSERT INTO rooms (room_id, room_type, price_per_month, max_people, current_people) VALUES
('A101', 'single', 1200000, 1, 0),
('A102', 'double', 900000, 2, 2),
('B201', 'double', 950000, 2, 1),
('B202', 'single', 1300000, 1, 0);

INSERT INTO rental_information (account_id, room_id, room_rental_date) VALUES
(5, 'A102', '2025-02-10 08:00:00'),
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
    phone,
    email
FROM account;

CREATE VIEW view_manager AS
SELECT
    account_id,
    fullname,
    phone,
    email
FROM account
WHERE role = 'manager';


CREATE VIEW view_student AS
SELECT
    s.account_id,
    a.fullname,
    a.phone,
    a.email,
    s.class_name,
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
    a.email,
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

CREATE VIEW view_fee AS
SELECT
    *
FROM fee;

CREATE VIEW view_information AS
SELECT
    r.room_id,
    r.price_per_month,
    r.max_people,
    r.current_people,
    a.account_id,
    a.fullname,
    a.phone,
    a.email,
    s.class_name,
    s.gender,
    ri.room_rental_date
FROM rooms r
INNER JOIN rental_information ri ON r.room_id = ri.room_id
INNER JOIN student s ON ri.account_id = s.account_id
INNER JOIN account a ON s.account_id = a.account_id;


-- view_account,  view_manager, view_student, view_rooms, view_rental_information, view_utility, view_information
SELECT * FROM view_fee;
DESC student;


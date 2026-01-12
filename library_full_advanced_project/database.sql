
CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

CREATE TABLE IF NOT EXISTS users (
    username VARCHAR(50) PRIMARY KEY,
    password VARCHAR(50),
    role VARCHAR(10)
);

INSERT IGNORE INTO users VALUES
('admin','admin123','admin'),
('user1','user123','user');

CREATE TABLE IF NOT EXISTS books (
    id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100),
    author VARCHAR(100),
    publisher VARCHAR(100),
    category VARCHAR(50),
    status VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS issued_books (
    issue_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id VARCHAR(10),
    student VARCHAR(100),
    issue_date DATE,
    due_date DATE,
    return_date DATE,
    fine INT DEFAULT 0
);

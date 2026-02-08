CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    dob DATE,
    email VARCHAR(100) UNIQUE,
    password VARCHAR(256),
    phone VARCHAR(20),
    display_name VARCHAR(100) UNIQUE,
    provider ENUM('manual', 'google') DEFAULT 'manual'
);

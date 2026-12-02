-- Run manually as a local MySQL administrator. Replace the placeholder locally.
-- Full privileges are limited to the local teaching database, not the MySQL server.
CREATE USER IF NOT EXISTS 'bioinfo_demo'@'127.0.0.1' IDENTIFIED BY 'SET_A_LOCAL_PASSWORD';
GRANT ALL PRIVILEGES ON bioinfo_database_demo.* TO 'bioinfo_demo'@'127.0.0.1';

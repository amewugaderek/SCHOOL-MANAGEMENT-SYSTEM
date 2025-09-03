CREATE DATABASE IF NOT EXISTS sms_final;
CREATE USER IF NOT EXISTS 'sms_dev'@'localhost' IDENTIFIED BY 'sms_dev_pwd_12DD';
GRANT ALL PRIVILEGES ON `sms_final`.* TO 'sms_dev'@'localhost';
GRANT SELECT ON `performance_schema`.* TO 'sms_dev'@'localhost';
FLUSH PRIVILEGES;
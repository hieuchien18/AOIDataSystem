import pymysql
import os
import sys
import getpass


def create_database():
    # 数据库配置
    host = input("请输入数据库主机地址 (默认: localhost): ") or "localhost"
    username = input("请输入数据库用户名 (默认: root): ") or "root"
    password = getpass.getpass("请输入数据库密码: ")

    try:
        # 创建数据库连接
        connection = pymysql.connect(
            host=host,
            user=username,
            password=password,
            charset='utf8mb4'
        )
        with connection.cursor() as cursor:
            print("创建数据库 'smt_data'...")
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS `smt_data` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            # 切换到新创建的数据库
            cursor.execute("USE `smt_data`")
            print("创建数据表...")
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `smt_a_t1` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `type` VARCHAR(50) NOT NULL,
                `line` VARCHAR(50) NOT NULL,
                `station` VARCHAR(50) NOT NULL,
                `model` VARCHAR(100) NOT NULL,
                `attack_time` DATETIME NOT NULL,
                `image_path` VARCHAR(255) NOT NULL,
                `barcode` VARCHAR(100),
                `board_id` VARCHAR(100),
                `location` VARCHAR(100),
                `status` VARCHAR(50),
                `error_type` VARCHAR(100),
                `total` INT,
                `good` INT,
                `fail` INT,
                `rpass` INT,
                `yield_rate` FLOAT,
                `fpy_rate` FLOAT,
                `ppm` FLOAT,
                `dpmo` FLOAT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `create_by` VARCHAR(50),
                `update_time` DATETIME ON UPDATE CURRENT_TIMESTAMP,
                `update_by` VARCHAR(50),
                `remark` TEXT,
                INDEX `idx_type` (`type`),
                INDEX `idx_line` (`line`),
                INDEX `idx_station` (`station`),
                INDEX `idx_model` (`model`),
                INDEX `idx_attack_time` (`attack_time`),
                INDEX `idx_barcode` (`barcode`),
                INDEX `idx_location` (`location`),
                INDEX `idx_line_model` (`line`, `model`),
                INDEX `idx_model_time` (`model`, `attack_time`),
                INDEX `idx_location_time` (`location`, `attack_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `smt_a_t2` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `type` VARCHAR(50) NOT NULL,
                `line` VARCHAR(50) NOT NULL,
                `station` VARCHAR(50) NOT NULL,
                `model` VARCHAR(100) NOT NULL,
                `attack_time` DATETIME NOT NULL,
                `image_path` VARCHAR(255) NOT NULL,
                `barcode` VARCHAR(100),
                `board_id` VARCHAR(100),
                `location` VARCHAR(100),
                `status` VARCHAR(50),
                `error_type` VARCHAR(100),
                `total` INT,
                `good` INT,
                `fail` INT,
                `rpass` INT,
                `yield_rate` FLOAT,
                `fpy_rate` FLOAT,
                `ppm` FLOAT,
                `dpmo` FLOAT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `create_by` VARCHAR(50),
                `update_time` DATETIME ON UPDATE CURRENT_TIMESTAMP,
                `update_by` VARCHAR(50),
                `remark` TEXT,
                INDEX `idx_type` (`type`),
                INDEX `idx_line` (`line`),
                INDEX `idx_station` (`station`),
                INDEX `idx_model` (`model`),
                INDEX `idx_attack_time` (`attack_time`),
                INDEX `idx_barcode` (`barcode`),
                INDEX `idx_location` (`location`),
                INDEX `idx_line_model` (`line`, `model`),
                INDEX `idx_model_time` (`model`, `attack_time`),
                INDEX `idx_location_time` (`location`, `attack_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `smt_a_t3` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `type` VARCHAR(50) NOT NULL,
                `line` VARCHAR(50) NOT NULL,
                `station` VARCHAR(50) NOT NULL,
                `model` VARCHAR(100) NOT NULL,
                `attack_time` DATETIME NOT NULL,
                `image_path` VARCHAR(255) NOT NULL,
                `barcode` VARCHAR(100),
                `board_id` VARCHAR(100),
                `location` VARCHAR(100),
                `status` VARCHAR(50),
                `error_type` VARCHAR(100),
                `total` INT,
                `good` INT,
                `fail` INT,
                `rpass` INT,
                `yield_rate` FLOAT,
                `fpy_rate` FLOAT,
                `ppm` FLOAT,
                `dpmo` FLOAT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `create_by` VARCHAR(50),
                `update_time` DATETIME ON UPDATE CURRENT_TIMESTAMP,
                `update_by` VARCHAR(50),
                `remark` TEXT,
                INDEX `idx_type` (`type`),
                INDEX `idx_line` (`line`),
                INDEX `idx_station` (`station`),
                INDEX `idx_model` (`model`),
                INDEX `idx_attack_time` (`attack_time`),
                INDEX `idx_barcode` (`barcode`),
                INDEX `idx_location` (`location`),
                INDEX `idx_line_model` (`line`, `model`),
                INDEX `idx_model_time` (`model`, `attack_time`),
                INDEX `idx_location_time` (`location`, `attack_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `smt_b_t4` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `type` VARCHAR(50) NOT NULL,
                `line` VARCHAR(50) NOT NULL,
                `station` VARCHAR(50) NOT NULL,
                `model` VARCHAR(100) NOT NULL,
                `attack_time` DATETIME NOT NULL,
                `image_path` VARCHAR(255) NOT NULL,
                `barcode` VARCHAR(100),
                `board_id` VARCHAR(100),
                `location` VARCHAR(100),
                `status` VARCHAR(50),
                `error_type` VARCHAR(100),
                `total` INT,
                `good` INT,
                `fail` INT,
                `rpass` INT,
                `yield_rate` FLOAT,
                `fpy_rate` FLOAT,
                `ppm` FLOAT,
                `dpmo` FLOAT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `create_by` VARCHAR(50),
                `update_time` DATETIME ON UPDATE CURRENT_TIMESTAMP,
                `update_by` VARCHAR(50),
                `remark` TEXT,
                INDEX `idx_type` (`type`),
                INDEX `idx_line` (`line`),
                INDEX `idx_station` (`station`),
                INDEX `idx_model` (`model`),
                INDEX `idx_attack_time` (`attack_time`),
                INDEX `idx_barcode` (`barcode`),
                INDEX `idx_location` (`location`),
                INDEX `idx_line_model` (`line`, `model`),
                INDEX `idx_model_time` (`model`, `attack_time`),
                INDEX `idx_location_time` (`location`, `attack_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `smt_c_t5` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `type` VARCHAR(50) NOT NULL,
                `line` VARCHAR(50) NOT NULL,
                `station` VARCHAR(50) NOT NULL,
                `model` VARCHAR(100) NOT NULL,
                `attack_time` DATETIME NOT NULL,
                `image_path` VARCHAR(255) NOT NULL,
                `barcode` VARCHAR(100),
                `board_id` VARCHAR(100),
                `location` VARCHAR(100),
                `status` VARCHAR(50),
                `error_type` VARCHAR(100),
                `total` INT,
                `good` INT,
                `fail` INT,
                `rpass` INT,
                `yield_rate` FLOAT,
                `fpy_rate` FLOAT,
                `ppm` FLOAT,
                `dpmo` FLOAT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `create_by` VARCHAR(50),
                `update_time` DATETIME ON UPDATE CURRENT_TIMESTAMP,
                `update_by` VARCHAR(50),
                `remark` TEXT,
                INDEX `idx_type` (`type`),
                INDEX `idx_line` (`line`),
                INDEX `idx_station` (`station`),
                INDEX `idx_model` (`model`),
                INDEX `idx_attack_time` (`attack_time`),
                INDEX `idx_barcode` (`barcode`),
                INDEX `idx_location` (`location`),
                INDEX `idx_line_model` (`line`, `model`),
                INDEX `idx_model_time` (`model`, `attack_time`),
                INDEX `idx_location_time` (`location`, `attack_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `smt_d_t6` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `type` VARCHAR(50) NOT NULL,
                `line` VARCHAR(50) NOT NULL,
                `station` VARCHAR(50) NOT NULL,
                `model` VARCHAR(100) NOT NULL,
                `attack_time` DATETIME NOT NULL,
                `image_path` VARCHAR(255) NOT NULL,
                `barcode` VARCHAR(100),
                `board_id` VARCHAR(100),
                `location` VARCHAR(100),
                `status` VARCHAR(50),
                `error_type` VARCHAR(100),
                `total` INT,
                `good` INT,
                `fail` INT,
                `rpass` INT,
                `yield_rate` FLOAT,
                `fpy_rate` FLOAT,
                `ppm` FLOAT,
                `dpmo` FLOAT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `create_by` VARCHAR(50),
                `update_time` DATETIME ON UPDATE CURRENT_TIMESTAMP,
                `update_by` VARCHAR(50),
                `remark` TEXT,
                INDEX `idx_type` (`type`),
                INDEX `idx_line` (`line`),
                INDEX `idx_station` (`station`),
                INDEX `idx_model` (`model`),
                INDEX `idx_attack_time` (`attack_time`),
                INDEX `idx_barcode` (`barcode`),
                INDEX `idx_location` (`location`),
                INDEX `idx_line_model` (`line`, `model`),
                INDEX `idx_model_time` (`model`, `attack_time`),
                INDEX `idx_location_time` (`location`, `attack_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # 用户表
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS `user` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `username` VARCHAR(100) NOT NULL UNIQUE,
                `password_hash` VARCHAR(200) NOT NULL,
                `is_admin` TINYINT(1) DEFAULT 0,
                `permissions` TEXT,
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
                `last_login` DATETIME
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            cursor.execute("""
            INSERT INTO `user` (`username`, `password_hash`, `is_admin`, `permissions`)
            VALUES ('admin', 'admin', 1, '{"a_logimage": true, "b_logimage": true, "c_logimage": true, "d_logimage": true}')
            ON DUPLICATE KEY UPDATE `username`=`username`
            """)

            connection.commit()
            try:
                for table in ['smt_a_t1', 'smt_a_t2', 'smt_a_t3', 'smt_b_t4', 'smt_c_t5', 'smt_d_t6']:
                    print(f"为表 {table} 创建分区...")

                    cursor.execute(f"""
                    SELECT TABLE_NAME FROM information_schema.PARTITIONS 
                    WHERE TABLE_SCHEMA = 'smt_data' AND TABLE_NAME = '{table}' 
                    AND PARTITION_NAME IS NOT NULL LIMIT 1
                    """)

                    is_partitioned = cursor.fetchone()

                    if not is_partitioned:
                        cursor.execute(f"""
                        ALTER TABLE `{table}` PARTITION BY RANGE (TO_DAYS(attack_time)) (
                            PARTITION p_2025_01 VALUES LESS THAN (TO_DAYS('2025-02-01')),
                            PARTITION p_2025_02 VALUES LESS THAN (TO_DAYS('2025-03-01')),
                            PARTITION p_2025_03 VALUES LESS THAN (TO_DAYS('2025-04-01')),
                            PARTITION p_2025_04 VALUES LESS THAN (TO_DAYS('2025-05-01')),
                            PARTITION p_2025_05 VALUES LESS THAN (TO_DAYS('2025-06-01')),
                            PARTITION p_2025_06 VALUES LESS THAN (TO_DAYS('2025-07-01')),
                            PARTITION p_2025_07 VALUES LESS THAN (TO_DAYS('2025-08-01')),
                            PARTITION p_2025_08 VALUES LESS THAN (TO_DAYS('2025-09-01')),
                            PARTITION p_2025_09 VALUES LESS THAN (TO_DAYS('2025-10-01')),
                            PARTITION p_2025_10 VALUES LESS THAN (TO_DAYS('2025-11-01')),
                            PARTITION p_2025_11 VALUES LESS THAN (TO_DAYS('2025-12-01')),
                            PARTITION p_2025_12 VALUES LESS THAN (TO_DAYS('2026-01-01')),
                            PARTITION p_2026_01 VALUES LESS THAN (TO_DAYS('2026-02-01')),
                            PARTITION p_2026_02 VALUES LESS THAN (TO_DAYS('2026-03-01')),
                            PARTITION p_2026_03 VALUES LESS THAN (TO_DAYS('2026-04-01')),
                            PARTITION p_2026_04 VALUES LESS THAN (TO_DAYS('2026-05-01')),
                            PARTITION p_2026_05 VALUES LESS THAN (TO_DAYS('2026-06-01')),
                            PARTITION p_2026_06 VALUES LESS THAN (TO_DAYS('2026-07-01')),
                            PARTITION p_2026_07 VALUES LESS THAN (TO_DAYS('2026-08-01')),
                            PARTITION p_2026_08 VALUES LESS THAN (TO_DAYS('2026-09-01')),
                            PARTITION p_2026_09 VALUES LESS THAN (TO_DAYS('2026-10-01')),
                            PARTITION p_2026_10 VALUES LESS THAN (TO_DAYS('2026-11-01')),
                            PARTITION p_2026_11 VALUES LESS THAN (TO_DAYS('2026-12-01')),
                            PARTITION p_2026_12 VALUES LESS THAN (TO_DAYS('2027-01-01')),
                            PARTITION p_future VALUES LESS THAN MAXVALUE
                        )
                        """)
            except Exception as e:
                print(f"创建分区时出现错误: {e}")
                print("请注意：分区功能需要MySQL 5.7或更高版本，且数据库表需要拥有主键。")

            connection.commit()
            update_config(host, username, password)

    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)
    finally:
        if connection:
            connection.close()


def update_config(host, username, password):
    try:
        with open('.env', 'w') as f:
            f.write(f"SQLALCHEMY_DATABASE_URI=mysql+pymysql://{username}:{password}@{host}/smt_data\n")
            f.write("SECRET_KEY=smt_data_management_secret_key\n")
        print("配置文件已更新")

        uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static/uploads')
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
            print(f"创建上传目录: {uploads_dir}")
    except Exception as e:
        print(f"更新配置文件时出错: {e}")


if __name__ == "__main__":
    create_database() 
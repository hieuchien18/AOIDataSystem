from AOIDataSystem import db
from datetime import datetime
from sqlalchemy import Index, text

# 基础模型类
class BaseModel:
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    type = db.Column(db.String(50), nullable=False, index=True)
    line = db.Column(db.String(50), nullable=False, index=True)
    station = db.Column(db.String(50), nullable=False, index=True)
    model = db.Column(db.String(100), nullable=False, index=True)
    attack_time = db.Column(db.DateTime, nullable=False, index=True)
    image_path = db.Column(db.String(255), nullable=False)
    barcode = db.Column(db.String(100), index=True)
    board_id = db.Column(db.String(100))
    location = db.Column(db.String(100), index=True)
    status = db.Column(db.String(50))
    error_type = db.Column(db.String(100))
    total = db.Column(db.Integer)
    good = db.Column(db.Integer)
    fail = db.Column(db.Integer)
    rpass = db.Column(db.Integer)
    yield_rate = db.Column(db.Float)
    fpy_rate = db.Column(db.Float)
    ppm = db.Column(db.Float)
    dpmo = db.Column(db.Float)
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_by = db.Column(db.String(50))
    update_time = db.Column(db.DateTime, onupdate=datetime.now)
    update_by = db.Column(db.String(50))
    remark = db.Column(db.Text)


class SmtAT1(BaseModel, db.Model):
    __tablename__ = 'smt_a_t1'
    
class SmtAT2(BaseModel, db.Model):
    __tablename__ = 'smt_a_t2'
    
class SmtAT3(BaseModel, db.Model):
    __tablename__ = 'smt_a_t3'


class SmtBT4(BaseModel, db.Model):
    __tablename__ = 'smt_b_t4'
    

class SmtCT5(BaseModel, db.Model):
    __tablename__ = 'smt_c_t5'
    

class SmtDT6(BaseModel, db.Model):
    __tablename__ = 'smt_d_t6'

# 创建组合索引以提高查询性能
def create_indices():
    for cls in [SmtAT1, SmtAT2, SmtAT3, SmtBT4, SmtCT5, SmtDT6]:
        table_name = cls.__tablename__
        # 创建常用查询组合的复合索引
        db.engine.execute(text(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_line_model ON {table_name} (line, model)"))
        db.engine.execute(text(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_model_time ON {table_name} (model, attack_time)"))
        db.engine.execute(text(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_location_time ON {table_name} (location, attack_time)"))
        db.engine.execute(text(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_barcode ON {table_name} (barcode)"))
        
# 分区表设计（用于提高大数据量查询性能）
def create_partitions():
    # 为每个表创建时间分区
    for cls in [SmtAT1, SmtAT2, SmtAT3, SmtBT4, SmtCT5, SmtDT6]:
        table_name = cls.__tablename__
        try:
            db.engine.execute(text(f"""
                ALTER TABLE {table_name} PARTITION BY RANGE (TO_DAYS(attack_time)) (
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
                );
            """))
        except:
            pass 
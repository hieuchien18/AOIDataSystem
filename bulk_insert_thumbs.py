from AOIDataSystem import app, db
from models import SmtAT1
from datetime import datetime
import os

# THƯ MỤC THẬT chứa ảnh thumb
BASE_DIR = r"C:\Users\Nguyen_Hieu\Downloads\AOIDataSystem\AOIDataSystem\AOIDataSystem\static\thumbs"

with app.app_context():
    count = 0
    for filename in os.listdir(BASE_DIR):
        if not filename.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
            continue

        # DB CHỈ LƯU ĐƯỜNG DẪN TƯƠNG ĐỐI
        image_path = f"thumbs/{filename}"

        record = SmtAT1(
            type="image",
            line="L1",
            station="AOI",
            model="Model_Test",
            attack_time=datetime.now(),
            image_path=image_path,        # 👈 KHÔNG LƯU C:\\... nữa
            barcode=f"BC_{filename}",
            board_id="BOARD01",
            location="X10,Y20",
            status="NG",
            error_type="AUTO",
            total=100,
            good=90,
            fail=10,
            rpass=0,
            yield_rate=90.0,
            fpy_rate=90.0,
            ppm=100000,
            dpmo=100000,
            remark="Auto inserted bulk thumb",
            create_by="admin",
            create_time=datetime.now()
        )

        db.session.add(record)
        count += 1

    db.session.commit()
    print(f"Đã insert {count} bản ghi từ thư mục thumbs!")

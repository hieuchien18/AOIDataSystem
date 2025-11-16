import os

thumbs_dir = r"C:\Users\Nguyen_Hieu\Downloads\AOIDataSystem\AOIDataSystem\AOIDataSystem\static\thumbs"
output_file = r"C:\Users\Nguyen_Hieu\Downloads\AOIDataSystem\AOIDataSystem\AOIDataSystem\thumbs_list.txt"

def save_thumb_filenames():
    if not os.path.exists(thumbs_dir):
        print("Folder không tồn tại:", thumbs_dir)
        return

    valid_ext = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')

    filenames = [f for f in os.listdir(thumbs_dir)
                 if os.path.isfile(os.path.join(thumbs_dir, f)) and f.lower().endswith(valid_ext)]

    with open(output_file, "w", encoding="utf-8") as txt:
        for name in filenames:
            txt.write(name + "\n")

    print(f"Đã lưu {len(filenames)} file ảnh vào: {output_file}")

save_thumb_filenames()

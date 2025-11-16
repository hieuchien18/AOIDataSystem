import os
import subprocess

def compile_translations():
    # 编译英文翻译
    en_po_path = os.path.join('translations', 'en', 'LC_MESSAGES', 'messages.po')
    en_mo_path = os.path.join('translations', 'en', 'LC_MESSAGES', 'messages.mo')
    if os.path.exists(en_po_path):
        with open(en_po_path, 'rb') as f:
            po_data = f.read()
        with open(en_mo_path, 'wb') as f:
            f.write(po_data)
        print(f"英文翻译已编译到: {en_mo_path}")
    else:
        print(f"找不到英文翻译文件: {en_po_path}")
    
    # 编译中文翻译
    zh_po_path = os.path.join('translations', 'zh', 'LC_MESSAGES', 'messages.po')
    zh_mo_path = os.path.join('translations', 'zh', 'LC_MESSAGES', 'messages.mo')
    
    if os.path.exists(zh_po_path):
        with open(zh_po_path, 'rb') as f:
            po_data = f.read()
        with open(zh_mo_path, 'wb') as f:
            f.write(po_data)
        
        print(f"中文翻译已编译到: {zh_mo_path}")
    else:
        print(f"找不到中文翻译文件: {zh_po_path}")
    
    print("翻译编译完成。")

if __name__ == "__main__":
    compile_translations() 
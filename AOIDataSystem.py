from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, session, send_file, abort)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (LoginManager, UserMixin, login_user,
                         login_required, logout_user, current_user)
from flask_caching import Cache
import os
import configparser
from waitress import serve
from time import time
from werkzeug.security import generate_password_hash, check_password_hash
import json
from werkzeug.utils import safe_join

# 读配置
ini_path = os.path.join(os.path.dirname(__file__), 'config.ini')
cfg = configparser.ConfigParser()

defaults = {
    'server': {'host': '0.0.0.0', 'port': '8080', 'threads': '12'},
    # database 部分原本是为 MySQL 设计的，现在我们改用 SQL Server，
    # 所以这些 user/password/port 不再用于 SQLAlchemy_DATABASE_URI
    'database': {'user': 'root', 'password': 'SMTAOI@123',
                 'host': 'localhost', 'port': '3306',
                 'db': 'smt_data', 'charset': 'utf8mb4'},
    'paths': {'upload_folders': r'E:\BASMT_BK;F:\BASMT_BK;D:\BASMT_BK'}
}

for sec, kv in defaults.items():
    cfg.add_section(sec)
    for k, v in kv.items():
        cfg[sec][k] = v

if os.path.exists(ini_path):
    cfg.read(ini_path, encoding='utf-8')

# 多目录
raw = cfg.get('paths', 'upload_folders', fallback='') or \
      cfg.get('paths', 'upload_folder', fallback='')
UPLOAD_FOLDERS = [p.strip() for p in raw.split(';') if p.strip()]

SERVER_HOST = cfg.get('server', 'host')
SERVER_PORT = cfg.getint('server', 'port')
SERVER_THREADS = cfg.getint('server', 'threads')

# 这些变量目前 không dùng cho SQL Server nữa,
# nhưng cứ giữ lại nếu sau này bạn muốn dùng lại MySQL
DB_USER, DB_PWD = cfg.get('database', 'user'), cfg.get('database', 'password')
DB_HOST = cfg.get('database', 'host')
DB_PORT = cfg.getint('database', 'port')
DB_NAME = cfg.get('database', 'db')
DB_CHARSET = cfg.get('database', 'charset')

app = Flask(__name__, static_folder='static')

# 💡 ĐIỂM QUAN TRỌNG NHẤT: dùng SQL Server qua pyodbc, KHÔNG còn mysql+pymysql nữa
app.config.update(
    SECRET_KEY='smt_data_management_secret_key',
    SQLALCHEMY_DATABASE_URI=(
        'mssql+pyodbc://DESKTOP-U96TGAN\\SQLEXPRESS/smt_data?'
        'driver=ODBC+Driver+17+for+SQL+Server&'
        'trusted_connection=yes'
    ),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    UPLOAD_FOLDERS=UPLOAD_FOLDERS,
    UPLOAD_FOLDER=UPLOAD_FOLDERS[0] if UPLOAD_FOLDERS else '.',
    CACHE_TYPE='SimpleCache',
    CACHE_DEFAULT_TIMEOUT=300,
    SQLALCHEMY_POOL_SIZE=10,
    SQLALCHEMY_MAX_OVERFLOW=20,
    SQLALCHEMY_POOL_TIMEOUT=30,
    SQLALCHEMY_POOL_RECYCLE=1800
)

# 创建所有上传根目录
for folder in app.config['UPLOAD_FOLDERS']:
    os.makedirs(folder, exist_ok=True)
    os.makedirs(os.path.join(folder, 'images'), exist_ok=True)

# 扩展初始化
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
cache = Cache(app)

# 翻译字典
translations = {
    'en': {
        'SMT数据管理查询中心': 'SMT Data Management Center',
        'Fii数据管理中心': 'Fii Data Management Center',
        'SPD AOI数据系统': 'SPD AOI Data System',
        '登录': 'Login',
        '用户名': 'Username',
        '密码': 'Password',
        '仪表盘': 'Dashboard',
        '首页': 'Home',
        'AOI查询': 'AOI Query',
        'XRAY查询': 'XRAY Query',
        '高清图查询': 'HD image query',
        '维修查询': 'Maintenance Inquiry',
        '管理员': 'Administrator',
        '用户管理': 'User Management',
        '退出': 'Logout',
        '日志查询': 'Log Query',
        '图像查询': 'Image Query',
        '大图片查询': 'Big Image Query',
        '全图查询': 'Full map query',
        '查询条件': 'Search Criteria',
        '查询结果': 'Search Results',
        '一周PPM和DPMO趋势': 'Weekly PPM and DPMO Trends',
        '各型号良率分布': 'Yield Distribution by Model',
        '位置故障TOP10': 'Top 10 Location Failures',
        '类型': 'Type',
        '产线': 'Production Line',
        '条码': 'Barcode',
        '工站': 'Station',
        '位置': 'Location',
        '型号': 'Model',
        '开始日期': 'Start Date',
        '结束日期': 'End Date',
        '查询': 'Search',
        '重置': 'Reset',
        '显示/隐藏列': 'Show/Hide Columns',
        '时间': 'Time',
        '图片': 'Image',
        '图片路径': 'Image Path',
        '板号': 'Board ID',
        '状态': 'Status',
        '错误类型': 'Error Type',
        '良率统计': 'Yield Statistics',
        '创建信息': 'Creation Info',
        '更新信息': 'Update Info',
        '备注': 'Remarks',
        '操作': 'Actions',
        '添加记录': 'Add Record',
        '导出Excel': 'Export Excel',
        '总数': 'Total',
        '良品': 'Good',
        '不良': 'Fail',
        '返修': 'Repair',
        '良率': 'Yield',
        '首次良率': 'First Pass Yield',
        '下载日志': 'Download Log',
        '下载图片': 'Download Image',
        '编辑': 'Edit',
        '删除': 'Delete',
        '确定要删除此记录吗？': 'Are you sure you want to delete this record?',
        '删除成功': 'Delete successful',
        '删除失败': 'Delete failed',
        '删除请求发生错误': 'Error occurred during delete request',
        '上一页': 'Previous',
        '下一页': 'Next',
        '全部': 'All',
        '没有找到符合条件的记录': 'No records matching the criteria were found',
        '无图片': 'No Image',
        '设备记录查询': 'Equipment Records Query',
        '设备检测查询': 'Equipment Testing Query',
        '设备出货查询': 'Equipment Shipping Query',
        '设备维修查询': 'Equipment Repair Query',
        '日期': 'Date',
        '故障次数': 'Failure Count'
    }
}

@app.context_processor
def inject_translations():
    def translate(text):
        lang = session.get('lang', 'zh')
        return translations.get(lang, {}).get(text, text) if lang != 'zh' else text
    return dict(_=translate)

# 缓存测试
@app.route("/test_cache")
@cache.cached(timeout=60)
def test_cache():
    return jsonify({"message": "这是Redis缓存测试内容", "timestamp": time()})

# 用户模型
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    permissions = db.Column(db.Text)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_permissions(self):
        return json.loads(self.permissions) if self.permissions else {}

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 下载
def find_file(rel_path: str):
    """
    在 UPLOAD_FOLDERS 中查找相对路径文件，返回绝对路径或 None
    """
    for root in app.config['UPLOAD_FOLDERS']:
        full = safe_join(root, rel_path)
        if os.path.isfile(full):
            return full
    return None

@app.route('/download/<path:rel_path>')
@login_required
def download_file(rel_path):
    abs_path = find_file(rel_path)
    if not abs_path:
        abort(404)
    return send_file(abs_path)

# 把其它路由和模型引入进来
from routes import *
from models import *

# 启动
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # 初始化 admin 用户（如果不存在）
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', is_admin=True)
            admin.set_password('admin')
            admin.permissions = json.dumps({
                'a_logimage': True, 'b_logimage': True,
                'c_logimage': True, 'd_logimage': True
            })
            db.session.add(admin)
            db.session.commit()

    # 使用 waitress 作为生产服务器
    serve(app, host=SERVER_HOST, port=SERVER_PORT, threads=SERVER_THREADS)

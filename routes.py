# import hashlib
# from PIL import Image
from flask import render_template, request, redirect, url_for, flash, jsonify, session, send_file, current_app
from flask_login import login_user, logout_user, login_required, current_user
# from werkzeug.security import generate_password_hash
from sqlalchemy import text, or_, and_, func
import json
from datetime import datetime, timedelta
import pandas as pd
import os
# import zipfile
import io
from flask import send_file, abort
from werkzeug.utils import secure_filename
# from urllib.parse import unquote
# from PIL import Image
from models import SmtAT1, SmtAT2, SmtAT3, SmtBT4, SmtCT5, SmtDT6
from AOIDataSystem import app, db, User, cache
import uuid
from dateutil import parser
from flask import session
from my_i18n import _
from AOIDataSystem import app, find_file
import mimetypes
import traceback
from pathlib import Path
def parse_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0

def parse_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0

# 用户认证路由
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next', url_for('index'))
            return redirect(next_page)
        flash('用户名或密码错误')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# 管理员用户管理路由
@app.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        flash('权限不足')
        return redirect(url_for('index'))
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/users/create', methods=['GET', 'POST'])
@login_required
def create_user():
    if not current_user.is_admin:
        flash('权限不足')
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        is_admin = 'is_admin' in request.form
        
        permissions = {
            'a_logimage': 'a_logimage' in request.form,
            'b_logimage': 'b_logimage' in request.form,
            'c_logimage': 'c_logimage' in request.form,
            'd_logimage': 'd_logimage' in request.form
        }
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在')
            return redirect(url_for('create_user'))
        
        user = User(username=username, is_admin=is_admin, permissions=json.dumps(permissions))
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('用户创建成功')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/create_user.html')

@app.route('/admin/users/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_user(id):
    if not current_user.is_admin:
        flash('权限不足')
        return redirect(url_for('index'))
    
    user = User.query.get_or_404(id)
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        is_admin = 'is_admin' in request.form
        
        permissions = {
            'a_logimage': 'a_logimage' in request.form,
            'b_logimage': 'b_logimage' in request.form,
            'c_logimage': 'c_logimage' in request.form,
            'd_logimage': 'd_logimage' in request.form
        }
        
        existing_user = User.query.filter_by(username=username).first()
        if existing_user and existing_user.id != user.id:
            flash('用户名已存在')
            return redirect(url_for('edit_user', id=id))
        
        user.username = username
        if password:
            user.set_password(password)
        user.is_admin = is_admin
        user.permissions = json.dumps(permissions)
        
        db.session.commit()
        
        flash('用户更新成功')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/edit_user.html', user=user, permissions=user.get_permissions())

@app.route('/admin/users/delete/<int:id>', methods=['POST'])
@login_required
def delete_user(id):
    if not current_user.is_admin:
        flash('权限不足')
        return redirect(url_for('index'))
    
    if current_user.id == id:
        flash('不能删除当前用户')
        return redirect(url_for('admin_users'))
    
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    
    flash('用户删除成功')
    return redirect(url_for('admin_users'))

# 首页路由
@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/api/dashboard/data')
@login_required
def dashboard_data():
    from collections import Counter
    from sqlalchemy import tuple_
    from datetime import datetime, timedelta

    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    model = request.args.get('model')
    line = request.args.get('line')

    if not line and not model:
        return jsonify({'error': '请至少指定 line 或 model'}), 400
    if line or model:
        print('=== log 表全部 (line, model) ===')
        for tbl in (SmtAT1, SmtAT2, SmtAT3):
            rows = db.session.query(tbl.line, tbl.model).filter(tbl.type == 'log').distinct()
            for ln, md in rows:
                print(tbl.__tablename__, ln, md)
    log_pairs = set()
    for tbl in (SmtAT1, SmtAT2, SmtAT3):
        rows = db.session.query(
            tbl.line,
            func.replace(tbl.model, '_Post', '').label('model_clean')
        ).filter(tbl.type == 'log')
        if line:
            rows = rows.filter(tbl.line == line)
        log_pairs.update(rows.distinct().all())
    print("log_pairs =", log_pairs)

    def get_trend_data(table):
        q = db.session.query(
            table.attack_time,
            table.ppm,
            table.dpmo
        ).filter(
            table.attack_time.between(start_date, end_date),
            table.type == 'log'
        )
        if model:
            q = q.filter(table.model == model)
        if line:
            q = q.filter(table.line == line)
        return q.all()

    trend_data = get_trend_data(SmtAT1) + get_trend_data(SmtAT2) + get_trend_data(SmtAT3)
    trend_data.sort(key=lambda x: x.attack_time)
    dates = [t.attack_time.strftime('%Y-%m-%d %H:%M') for t in trend_data]
    ppm_values = [float(t.ppm  or 0) for t in trend_data]
    dpmo_values = [float(t.dpmo or 0) for t in trend_data]

    def latest_yield_query(table):
        q = db.session.query(
            table.line,
            table.model,
            table.yield_rate,
            table.fpy_rate,
            table.attack_time
        ).filter(table.type == 'log')
        if model:
            q = q.filter(table.model == model)
        if line:
            q = q.filter(table.line == line)
        return q.order_by(table.attack_time.desc()).limit(1)

    latest_rows = (
        latest_yield_query(SmtAT1)
        .union_all(latest_yield_query(SmtAT2))
        .union_all(latest_yield_query(SmtAT3))
        .all()
    )

    models = [f"{r.line}-{r.model}" for r in latest_rows]
    yield_vals = [float(r.yield_rate or 0) for r in latest_rows]
    fpy_vals = [float(r.fpy_rate or 0) for r in latest_rows]


    def get_locations(table):
        q = db.session.query(table.location) \
            .filter(
            table.attack_time.between(start_date, end_date),
            table.type == 'image',
            table.location.isnot(None),
            table.location != '',
            table.line == line,
            func.replace(table.model, '_Post', '') == func.replace(model or '', '_Post', '')
        )
        return q.all()

    if line or model:
        print('=== image 表全部 (line, model_raw, model_clean) ===')
        for tbl in (SmtAT1, SmtAT2, SmtAT3):
            rows = db.session.query(
                tbl.line,
                tbl.model,
                func.replace(tbl.model, '_Post', '')
            ).filter(
                tbl.type == 'image',
                tbl.location.isnot(None),
                tbl.location != ''
            ).distinct()
            for ln, raw, clean in rows:
                print(tbl.__tablename__, ln, raw, '->', clean)

    for tbl in (SmtAT1, SmtAT2, SmtAT3):
        rows = db.session.query(tbl.line, func.replace(tbl.model, '_Post', ''), tbl.location) \
            .filter(
            tbl.type == 'image',
            tbl.location.isnot(None),
            tbl.location != '',
            tuple_(tbl.line, func.replace(tbl.model, '_Post', '')).in_(log_pairs)
        )
        if line:
            rows = rows.filter(tbl.line == line)
        for ln, md, loc in rows:
            print(tbl.__tablename__, ln, md, loc)

    location_rows = get_locations(SmtAT1) + get_locations(SmtAT2) + get_locations(SmtAT3)

    counter = Counter()
    for row in location_rows:
        locs = [loc.strip() for loc in row.location.split(',') if loc.strip()]
        counter.update(locs)

    top_locations = counter.most_common(10)
    locations = [item[0] for item in top_locations]
    counts = [item[1] for item in top_locations]

    print('log_pairs =', log_pairs)
    print('location_rows count =', len(location_rows))
    print('top_locations =', top_locations)

    print("=== dashboard_data 返回结果 ===")
    print(json.dumps({
        'trend': {
            'timestamps': dates,
            'ppm': ppm_values,
            'dpmo': dpmo_values
        },
        'yield': {
            'models': models,
            'yield_rate': yield_vals,
            'fpy_rate': fpy_vals
        },
        'locationData': {
            'labels': locations,
            'counts': counts
        }
    }, ensure_ascii=False, indent=2))

    return jsonify({
        'trend': {
            'timestamps': dates,
            'ppm': ppm_values,
            'dpmo': dpmo_values
        },
        'yield': {
            'models': models,
            'yield_rate': yield_vals,
            'fpy_rate': fpy_vals
        },
        'locationData': {
            'labels': locations,
            'counts': counts
        }
    })


@app.route('/api/dashboard/options')
@login_required
def dashboard_options():
    # 获取型号，包含“炉后”
    models1 = db.session.query(SmtAT1.model).filter(SmtAT1.type == 'log', SmtAT1.model.like('%_Post%')).distinct().all()
    models2 = db.session.query(SmtAT2.model).filter(SmtAT2.type == 'log', SmtAT2.model.like('%_Post%')).distinct().all()
    models3 = db.session.query(SmtAT3.model).filter(SmtAT3.type == 'log', SmtAT3.model.like('%_Post%')).distinct().all()

    # 获取线体，必须是包含“炉后”型号的记录中提取
    lines1 = db.session.query(SmtAT1.line).filter(SmtAT1.type == 'log', SmtAT1.model.like('%_Post%')).distinct().all()
    lines2 = db.session.query(SmtAT2.line).filter(SmtAT2.type == 'log', SmtAT2.model.like('%_Post%')).distinct().all()
    lines3 = db.session.query(SmtAT3.line).filter(SmtAT3.type == 'log', SmtAT3.model.like('%_Post%')).distinct().all()


    all_models = set()
    all_lines = set()

    for model_list in [models1, models2, models3]:
        for model in model_list:
            if model.model:
                all_models.add(model.model)

    for line_list in [lines1, lines2, lines3]:
        for line in line_list:
            if line.line:
                all_lines.add(line.line)

    return jsonify({
        'models': sorted(list(all_models)),
        'lines': sorted(list(all_lines))
    })


# 获取产线下的所有型号
@app.route('/api/dashboard/models_by_line')
@login_required
def models_by_line():
    line = request.args.get('line')

    models1 = db.session.query(SmtAT1.model).filter(SmtAT1.type == 'log',SmtAT1.model.like('%_Post%'))
    models2 = db.session.query(SmtAT2.model).filter(SmtAT2.type == 'log',SmtAT2.model.like('%_Post%'))
    models3 = db.session.query(SmtAT3.model).filter(SmtAT3.type == 'log',SmtAT3.model.like('%_Post%'))

    if line:
        models1 = models1.filter(SmtAT1.line == line)
        models2 = models2.filter(SmtAT2.line == line)
        models3 = models3.filter(SmtAT3.line == line)

    # 合并所有型号并去重
    all_models = set()

    for model_list in [models1.distinct().all(), models2.distinct().all(), models3.distinct().all()]:
        for model in model_list:
            if model.model:
                all_models.add(model.model)

    return jsonify({
        'models': sorted(list(all_models))
    })

# 语言切换
@app.route('/language/<lang>')
def set_language(lang):
    session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

def perform_query(model_classes, query_params, page, per_page=20):
    query = None
    conditions = []

    for model_class in model_classes:
        subquery = db.session.query(model_class)

        # 添加查询条件
        if query_params.get('line'):
            subquery = subquery.filter(model_class.line == query_params.get('line'))
        if query_params.get('barcode'):
            subquery = subquery.filter(model_class.barcode == query_params.get('barcode'))
        if query_params.get('station'):
            subquery = subquery.filter(model_class.station == query_params.get('station'))
        if query_params.get('location'):
            subquery = subquery.filter(model_class.location == query_params.get('location'))
        if query_params.get('model'):
            subquery = subquery.filter(model_class.model == query_params.get('model'))

        if query_params.get('start_date') and query_params.get('end_date'):
            start_date = parser.parse(query_params['start_date'])
            end_date = parser.parse(query_params['end_date'])
            if len(query_params['end_date'].strip()) <= 10:  # 只有日期时补 23:59:59
                end_date = end_date.replace(hour=23, minute=59, second=59)
            subquery = subquery.filter(model_class.attack_time.between(start_date, end_date))

        if query_params.get('type'):
            subquery = subquery.filter(model_class.type == query_params.get('type'))

        if query is None:
            query = subquery
        else:
            query = query.union_all(subquery)

    # 分页
    # paginator = query.paginate(page=page, per_page=per_page, error_out=False)
    query = query.order_by(model_classes[0].attack_time.desc())
    paginator = query.paginate(page=page, per_page=per_page, error_out=False)

    results = paginator.items

    # 为每个结果添加表名信息
    results_with_table = []
    for result in results:
        # 确定结果来自哪个表
        for model_class in model_classes:
            # 检查结果是否是该模型的实例
            if hasattr(result, '__table__') and result.__table__.name == model_class.__tablename__:
                # 添加表名信息到结果对象
                result.__tablename__ = model_class.__tablename__
                break
        results_with_table.append(result)

    return results_with_table, paginator

# AOI查询
@app.route('/query/a', methods=['GET', 'POST'])
@login_required
def query_a():
    if not current_user.is_admin and not current_user.get_permissions().get('a_logimage'):
        flash('权限不足')
        return redirect(url_for('index'))

    results = []
    paginator = None
    query_type = request.args.get('query_type', 'log')  # 默认值
    params = {}

    if request.method == 'POST' or request.args.get('page'):
        query_type = request.form.get('query_type') or request.args.get('query_type', 'log')
        params = {
            'query_type': query_type,
            'line': request.form.get('line') or request.args.get('line'),
            'barcode': request.form.get('barcode') or request.args.get('barcode'),
            'station': request.form.get('station') or request.args.get('station'),
            'location': request.form.get('location') or request.args.get('location'),
            'model': request.form.get('model') or request.args.get('model'),
            'start_date': request.form.get('start_date') or request.args.get('start_date'),
            'end_date': request.form.get('end_date') or request.args.get('end_date'),
            'type': request.form.get('type') or request.args.get('type')
        }

        if 'page' in params:
            del params['page']

        page = int(request.args.get('page', 1))

        model_classes = [SmtAT1, SmtAT2, SmtAT3]
        results, paginator = perform_query(model_classes, params, page)
    else:
        query_type = request.args.get('query_type', 'log')
        type_value = request.args.get('type', query_type)
        two_days_ago = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
        type_value = request.args.get('type') or request.args.get('query_type') or 'log'

        q1 = db.session.query(SmtAT1).filter(
            SmtAT1.type == type_value,
            SmtAT1.attack_time >= two_days_ago
        ).order_by(SmtAT1.attack_time.desc()).limit(10).all()

        q2 = db.session.query(SmtAT2).filter(
            SmtAT2.type == type_value,
            SmtAT2.attack_time >= two_days_ago
        ).order_by(SmtAT2.attack_time.desc()).limit(10).all()

        q3 = db.session.query(SmtAT3).filter(
            SmtAT3.type == type_value,
            SmtAT3.attack_time >= two_days_ago
        ).order_by(SmtAT3.attack_time.desc()).limit(10).all()

        # 合并后在 Python 中排序，取前 10 条
        combined = sorted(q1 + q2 + q3, key=lambda x: x.attack_time, reverse=True)
        results = combined[:10]

        if not results:
            flash(_("近两天无数据"), "warning")

        params = {
            'query_type': query_type,
            'type': type_value
        }

    if 'page' in params:
        del params['page']

    return render_template('query/a.html',
                           results=results,
                           paginator=paginator,
                           query_type=query_type,
                           params=params,
                           current_locale=session.get('lang', 'zh')
                          )


# XRAY查询
@app.route('/query/b', methods=['GET', 'POST'])
@login_required
def query_b():
    if not current_user.is_admin and not current_user.get_permissions().get('b_logimage'):
        flash('权限不足')
        return redirect(url_for('index'))

    results = []
    paginator = None
    query_type = request.args.get('query_type', 'log')
    params = {}
    if request.method == 'POST' or request.args.get('page'):
        # 获取查询类型
        query_type = request.form.get('query_type') or request.args.get('query_type', 'log')
        params = {
            'query_type': query_type,
            'line': request.form.get('line') or request.args.get('line'),
            'barcode': request.form.get('barcode') or request.args.get('barcode'),
            'station': request.form.get('station') or request.args.get('station'),
            'location': request.form.get('location') or request.args.get('location'),
            'model': request.form.get('model') or request.args.get('model'),
            'start_date': request.form.get('start_date') or request.args.get('start_date'),
            'end_date': request.form.get('end_date') or request.args.get('end_date'),
            'type': request.form.get('type') or request.args.get('type')
        }
        if 'page' in params:
            del params['page']

        page = int(request.args.get('page', 1))
        model_classes = [SmtBT4]
        results, paginator = perform_query(model_classes, params, page)
    else:

        query_type = request.args.get('query_type', 'log')
        type_value = request.args.get('type', query_type)
        two_days_ago = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
        type_value = request.args.get('type') or request.args.get('query_type') or 'log'

        results = SmtBT4.query.filter(
            SmtBT4.type == type_value,
            SmtBT4.attack_time >= two_days_ago
        ).order_by(SmtBT4.attack_time.desc()).limit(10).all()

        if not results:
            flash(_("近两天无数据"), "warning")

        params = {
            'query_type': query_type,
            'type': type_value
        }

    if 'page' in params:
        del params['page']

    return render_template('query/b.html',
                           results=results,
                           paginator=paginator,
                           query_type=query_type,
                           params=params,
                           current_locale=session.get('lang', 'zh'))


# 高清图查询
@app.route('/query/c', methods=['GET', 'POST'])
@login_required
def query_c():
    if not current_user.is_admin and not current_user.get_permissions().get('c_logimage'):
        flash('权限不足')
        return redirect(url_for('index'))

    results = []
    paginator = None
    query_type = request.args.get('query_type', 'log')
    params = {}

    if request.method == 'POST' or request.args.get('page'):
        # 获取查询类型
        query_type = request.form.get('query_type') or request.args.get('query_type', 'log')
        params = {
            'query_type': query_type,
            'line': request.form.get('line') or request.args.get('line'),
            'barcode': request.form.get('barcode') or request.args.get('barcode'),
            'station': request.form.get('station') or request.args.get('station'),
            'location': request.form.get('location') or request.args.get('location'),
            'model': request.form.get('model') or request.args.get('model'),
            'start_date': request.form.get('start_date') or request.args.get('start_date'),
            'end_date': request.form.get('end_date') or request.args.get('end_date'),
            'type': request.form.get('type') or request.args.get('type')
        }
        if 'page' in params:
            del params['page']

        page = int(request.args.get('page', 1))

        # 查询设备出货表
        model_classes = [SmtCT5]
        results, paginator = perform_query(model_classes, params, page)
    else:
        # 默认显示最新10条记录
        query_type = request.args.get('query_type', 'log')
        type_value = request.args.get('type', query_type)
        two_days_ago = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
        type_value = request.args.get('type') or request.args.get('query_type') or 'log'
        results = SmtCT5.query.filter(
            SmtCT5.type == type_value,
            SmtCT5.attack_time >= two_days_ago
        ).order_by(SmtCT5.attack_time.desc()).limit(10).all()

        if not results:
            flash(_("近两天无数据"), "warning")

        params = {
            'query_type': query_type,
            'type': type_value
        }

    # 确保移除 page 参数
    if 'page' in params:
        del params['page']

    return render_template('query/c.html',
                           results=results,
                           paginator=paginator,
                           query_type=query_type,
                           params=params,
                           current_locale=session.get('lang', 'zh'))


# 维修查询
@app.route('/query/d', methods=['GET', 'POST'])
@login_required
def query_d():
    if not current_user.is_admin and not current_user.get_permissions().get('d_logimage'):
        flash('权限不足')
        return redirect(url_for('index'))
    results = []
    paginator = None
    query_type = request.args.get('query_type', 'log')
    params = {}
    if request.method == 'POST' or request.args.get('page'):
        query_type = request.form.get('query_type') or request.args.get('query_type', 'log')

        params = {
            'query_type': query_type,
            'line': request.form.get('line') or request.args.get('line'),
            'barcode': request.form.get('barcode') or request.args.get('barcode'),
            'station': request.form.get('station') or request.args.get('station'),
            'location': request.form.get('location') or request.args.get('location'),
            'model': request.form.get('model') or request.args.get('model'),
            'start_date': request.form.get('start_date') or request.args.get('start_date'),
            'end_date': request.form.get('end_date') or request.args.get('end_date'),
            'type': request.form.get('type') or request.args.get('type')
        }

        if 'page' in params:
            del params['page']
        page = int(request.args.get('page', 1))

        model_classes = [SmtDT6]
        results, paginator = perform_query(model_classes, params, page)
    else:

        query_type = request.args.get('query_type', 'log')
        type_value = request.args.get('type', query_type)

        two_days_ago = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
        type_value = request.args.get('type') or request.args.get('query_type') or 'log'
        results = SmtDT6.query.filter(
            SmtDT6.type == type_value,
            SmtDT6.attack_time >= two_days_ago
        ).order_by(SmtDT6.attack_time.desc()).limit(10).all()

        if not results:
            flash(_("近两天无数据"), "warning")

        params = {
            'query_type': query_type,
            'type': type_value
        }

    if 'page' in params:
        del params['page']

    return render_template('query/d.html',
                           results=results,
                           paginator=paginator,
                           query_type=query_type,
                           params=params,
                           current_locale=session.get('lang', 'zh'))

@app.route('/download/image/<path:image_path>')
@login_required
def download_image(image_path):
    from urllib.parse import unquote
    from AOIDataSystem import find_file

    image_path = unquote(image_path).replace('\\', '/')
    if image_path.startswith('bk/'):
        image_path = image_path[3:]

    abs_path = find_file(image_path)
    if not abs_path:
        return "文件不存在", 404

    print(f"下载图片: {abs_path}")
    return send_file(abs_path, as_attachment=True)


@app.route('/view/image/<path:image_path>')
@login_required
def view_image(image_path):
    from urllib.parse import unquote
    from AOIDataSystem import find_file

    image_path = unquote(image_path).replace('\\', '/')
    if image_path.startswith('bk/'):
        image_path = image_path[3:]

    abs_path = find_file(image_path)
    if not abs_path:
        return "原图不存在", 404
    print(f"图片显示路径: {abs_path}")
    return send_file(abs_path)



@app.route('/thumb/<path:image_path>')
@login_required
def serve_thumbnail(image_path):
    from urllib.parse import unquote
    from PIL import Image
    import os
    from AOIDataSystem import find_file
    from flask import current_app

    # Chuẩn hoá path
    image_path = unquote(image_path).replace('\\', '/')

    if image_path.startswith('bk/'):
        image_path = image_path[3:]

    # Tìm file gốc
    full_path = find_file(image_path)
    if not full_path or not os.path.isfile(full_path):
        print(f"[文件不存在] image_path: {image_path}")
        return "原图不存在", 404

    # Thư mục lưu thumbnail: static/thumbs
    thumb_dir = os.path.join(current_app.static_folder, 'thumbs')
    os.makedirs(thumb_dir, exist_ok=True)

    # Tên file thumbnail: đổi / thành _
    base_name = image_path.replace('/', '_')
    thumb_name = f"{base_name}.jpg"
    thumb_path = os.path.join(thumb_dir, thumb_name)

    print(f"请求缩略图: full={full_path}, thumb={thumb_path}")

    try:
        if not os.path.exists(thumb_path):
            with Image.open(full_path) as img:
                img.thumbnail((100, 100))

                # Chuyển ảnh PNG / RGBA -> JPEG
                if img.mode not in ("RGB", "L"):
                    img = img.convert("RGB")

                img.save(thumb_path, "JPEG", quality=70, optimize=True)

        return send_file(thumb_path)
    except Exception as e:
        print(f"生成缩略图失败: {e} | 文件: {full_path}")
        return "缩略图生成失败", 500


# 日志下载路由
@app.route('/download/log/<table_name>/<int:id>')
@login_required
def download_log(table_name, id):
    model_map = {
        'smt_a_t1': SmtAT1,
        'smt_a_t2': SmtAT2,
        'smt_a_t3': SmtAT3,
        'smt_b_t4': SmtBT4,
        'smt_c_t5': SmtCT5,
        'smt_d_t6': SmtDT6
    }
    
    model = model_map.get(table_name)
    if not model:
        flash('表不存在')
        return redirect(url_for('index'))
    
    record = model.query.get(id)
    if not record:
        flash('记录不存在')
        return redirect(url_for('index'))

    data = {
        'id': [record.id],
        'type': [record.type],
        'line': [record.line],
        'station': [record.station],
        'model': [record.model],
        'attack_time': [record.attack_time],
        'image_path': [record.image_path],
        'barcode': [record.barcode],
        'board_id': [record.board_id],
        'location': [record.location],
        'status': [record.status],
        'error_type': [record.error_type],
        'total': [record.total],
        'good': [record.good],
        'fail': [record.fail],
        'rpass': [record.rpass],
        'yield_rate': [record.yield_rate],
        'fpy_rate': [record.fpy_rate],
        'ppm': [record.ppm],
        'dpmo': [record.dpmo],
        'create_time': [record.create_time],
        'create_by': [record.create_by],
        'update_time': [record.update_time],
        'update_by': [record.update_by],
        'remark': [record.remark]
    }
    
    df = pd.DataFrame(data)
    csv_data = df.to_csv(index=False)
    return send_file(
        io.BytesIO(csv_data.encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        attachment_filename=f'log_{table_name}_{id}.csv'
    ) 

@app.route('/api/delete/<table_name>/<int:id>', methods=['DELETE'])
@login_required
def delete_record(table_name, id):
    if not current_user.is_admin:
        return jsonify({
            'success': False,
            'message': '权限不足，只有管理员可以删除记录'
        }), 403

    model_map = {
        'smt_a_t1': SmtAT1,
        'smt_a_t2': SmtAT2,
        'smt_a_t3': SmtAT3,
        'smt_b_t4': SmtBT4,
        'smt_c_t5': SmtCT5,
        'smt_d_t6': SmtDT6
    }

    table_name_lower = table_name.lower()
    model_class = model_map.get(table_name_lower)

    if not model_class:
        return jsonify({
            'success': False,
            'message': '表不存在'
        }), 400

    record = model_class.query.get(id)
    if not record:
        found_record = None
        found_table = None

        for tbl_name, tbl_class in model_map.items():
            if tbl_name != table_name_lower:
                record_in_other_table = tbl_class.query.get(id)
                if record_in_other_table:
                    found_record = record_in_other_table
                    found_table = tbl_name
                    break

        if found_record:
            model_class = model_map.get(found_table)
            record = found_record
        else:
            return jsonify({
                'success': False,
                'message': '记录不存在'
            }), 404

    try:
        if record.image_path:
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], record.image_path)
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                except OSError as e:
                    print(f"Warning: Failed to delete image file {image_path}: {e}")
        db.session.delete(record)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'记录 {id} 已成功删除'
        })
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting record {id} from {table_name}: {e}")
        return jsonify({
            'success': False,
            'message': f'删除失败: {str(e)}'
        }), 500

# 添加SMT记录路由
@app.route('/admin/records/add', methods=['GET', 'POST'])
@login_required
def add_record():
    if not current_user.is_admin:
        flash('权限不足')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        table_name = request.form.get('table_name')
        model_map = {
            'smt_a_t1': SmtAT1,
            'smt_a_t2': SmtAT2,
            'smt_a_t3': SmtAT3,
            'smt_b_t4': SmtBT4,
            'smt_c_t5': SmtCT5,
            'smt_d_t6': SmtDT6
        }
        
        model_class = model_map.get(table_name)
        if not model_class:
            flash('无效的数据表名称')
            return redirect(url_for('add_record'))
        
        try:
            # 处理图片文件
            image_path = ''
            if 'image_file' in request.files and request.files['image_file'].filename:
                image_file = request.files['image_file']
                filename = f"{uuid.uuid4().hex}_{image_file.filename}"

                # 确保上传目录存在
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'images'), exist_ok=True)

                # 保存文件 - 确保使用正斜杠
                image_path = 'images/' + filename
                save_path = os.path.join(app.config['UPLOAD_FOLDER'], 'images', filename)
                image_file.save(save_path)
                print(f"图片保存路径: {save_path}")
                print(f"图片数据库路径: {image_path}")

            attack_time = datetime.strptime(request.form.get('attack_time'), '%Y-%m-%dT%H:%M')
            
            record = model_class(
                type=request.form.get('type'),
                line=request.form.get('line'),
                station=request.form.get('station'),
                model=request.form.get('model'),
                attack_time=attack_time,
                image_path=image_path,
                barcode=request.form.get('barcode'),
                board_id=request.form.get('board_id'),
                location=request.form.get('location'),
                status=request.form.get('status'),
                error_type=request.form.get('error_type'),
                total=parse_int(request.form.get('total')),
                good=parse_int(request.form.get('good')),
                fail=parse_int(request.form.get('fail')),
                rpass=parse_int(request.form.get('rpass')),
                yield_rate=parse_float(request.form.get('yield_rate')),
                fpy_rate=parse_float(request.form.get('fpy_rate')),
                ppm=parse_float(request.form.get('ppm')),
                dpmo=parse_float(request.form.get('dpmo')),
                remark=request.form.get('remark'),
                create_by=current_user.username,
                create_time=datetime.now()
            )
            
            db.session.add(record)
            db.session.commit()
            flash('记录已成功添加')
            query_routes = {
                'smt_a_t1': 'query_a',
                'smt_a_t2': 'query_a',
                'smt_a_t3': 'query_a',
                'smt_b_t4': 'query_b',
                'smt_c_t5': 'query_c',
                'smt_d_t6': 'query_d'
            }
            
            return redirect(url_for(query_routes[table_name]))
        
        except Exception as e:
            db.session.rollback()
            flash(f'添加记录时发生错误: {str(e)}')
    
    return render_template('admin/add_record.html')

@app.route('/admin/records/edit/<table_name>/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_record(table_name, id):
    try:
        print(f">>> edit_record 被调用：table={table_name}, id={id}")
        if not current_user.is_admin:
            print(">>> 权限不足，准备 redirect")
            flash('权限不足')
            return redirect(url_for('index'))
        print(">>> 权限通过")

        model_map = {
            'smt_a_t1': SmtAT1,
            'smt_a_t2': SmtAT2,
            'smt_a_t3': SmtAT3,
            'smt_b_t4': SmtBT4,
            'smt_c_t5': SmtCT5,
            'smt_d_t6': SmtDT6
        }

        table_name_lower = table_name.lower()
        model_class = model_map.get(table_name_lower)

        if not model_class:
            print(f">>> 表不存在：{table_name}，准备 abort(404)")
            flash(f'无效的数据表名称: {table_name}')
            return redirect(url_for('index'))
        print(">>> 表存在")

        record = model_class.query.get(id)
        if not record:
            print(f">>> 在表 {table_name} 中找不到记录 {id}，尝试在其他表中查找")
            found_record = None
            found_table = None

            for tbl_name, tbl_class in model_map.items():
                if tbl_name != table_name_lower:
                    record_in_other_table = tbl_class.query.get(id)
                    if record_in_other_table:
                        found_record = record_in_other_table
                        found_table = tbl_name
                        print(f">>> 在表 {tbl_name} 中找到记录 {id}")
                        break

            if found_record:
                print(f">>> 重定向到正确的表: {found_table}")
                return redirect(url_for('edit_record', table_name=found_table, id=id))
            else:
                print(f">>> 在所有表中都找不到记录 {id}")
                flash('记录不存在')
                return redirect(url_for('query_a'))

        print(f">>> 找到记录，继续处理编辑逻辑")

        if request.method == 'POST':

            required_fields = ['type', 'line', 'station', 'model', 'attack_time']
            for field in required_fields:
                if not request.form.get(field):
                    flash(f'错误: 字段 "{field}" 不能为空')
                    return render_template('admin/edit_record.html', record=record, table_name=table_name)

            if 'image_file' in request.files and request.files['image_file'].filename:
                image_file = request.files['image_file']

                filename = f"{uuid.uuid4().hex}_{secure_filename(image_file.filename)}"
                image_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'images')
                os.makedirs(image_dir, exist_ok=True)

                save_path = os.path.join(image_dir, filename)
                image_file.save(save_path)

                image_path = os.path.join('images', filename).replace('\\', '/')

                if record.image_path:
                    old_path = os.path.join(app.config['UPLOAD_FOLDER'], record.image_path)
                    if os.path.exists(old_path):
                        os.remove(old_path)

                record.image_path = image_path

            elif 'keep_image' not in request.form and record.image_path:
                old_path = os.path.join(app.config['UPLOAD_FOLDER'], record.image_path)
                if os.path.exists(old_path):
                    os.remove(old_path)
                record.image_path = None

            try:
                record.attack_time = datetime.strptime(
                    request.form['attack_time'],
                    '%Y-%m-%dT%H:%M'
                )
            except ValueError:
                flash('错误: 时间格式无效，请使用 YYYY-MM-DDTHH:MM 格式')
                return render_template('admin/edit_record.html', record=record, table_name=table_name)

            record.type = request.form['type']
            record.line = request.form['line']
            record.station = request.form['station']
            record.model = request.form['model']
            record.barcode = request.form.get('barcode', '')
            record.board_id = request.form.get('board_id', '')
            record.location = request.form.get('location', '')
            record.status = request.form.get('status', '')
            record.error_type = request.form.get('error_type', '')
            record.total = parse_int(request.form.get('total', 0))
            record.good = parse_int(request.form.get('good', 0))
            record.fail = parse_int(request.form.get('fail', 0))
            record.rpass = parse_int(request.form.get('rpass', 0))
            record.yield_rate = parse_float(request.form.get('yield_rate', 0.0))
            record.fpy_rate = parse_float(request.form.get('fpy_rate', 0.0))
            record.ppm = parse_float(request.form.get('ppm', 0.0))
            record.dpmo = parse_float(request.form.get('dpmo', 0.0))
            record.remark = request.form.get('remark', '')
            record.update_by = current_user.username
            record.update_time = datetime.now()

            db.session.commit()
            flash('记录已成功更新', 'success')

            query_routes = {
                'smt_a_t1': 'query_a',
                'smt_a_t2': 'query_a',
                'smt_a_t3': 'query_a',
                'smt_b_t4': 'query_b',
                'smt_c_t5': 'query_c',
                'smt_d_t6': 'query_d'
            }
            return redirect(url_for(query_routes[table_name.lower()]))
        return render_template('admin/edit_record.html',
                               record=record,
                               table_name=table_name)

    except Exception as e:
        print(f"编辑记录时发生错误: {str(e)}")
        print(traceback.format_exc())
        flash(f'编辑记录时发生错误: {str(e)}')
        return redirect(url_for('query_a'))
from flask import Flask, request, jsonify, render_template, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import os

from config import Config
from models import db, User, LogEntry
from parsers import parse_logs

# Указываем Flask, где искать шаблоны и статические файлы
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')

app = Flask(
    __name__,
    template_folder=FRONTEND_DIR,
    static_folder=FRONTEND_DIR,
    static_url_path='/static'
)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({'error': 'Unauthorized'}), 401

# Создание таблиц БД 
with app.app_context():
    db.create_all()
    print("Database tables created successfully")

# API авторизации
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        login_user(user)
        return jsonify({
            'success': True,
            'user': {
                'username': user.username,
                'id': user.id
            }
        })
    
    return jsonify({'success': False, 'error': 'Неверный логин или пароль'}), 401

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # Проверка данных
    if not username or not password:
        return jsonify({'success': False, 'error': 'Username и password обязательны'}), 400
    
    if len(username) < 3:
        return jsonify({'success': False, 'error': 'Username должен быть не менее 3 символов'}), 400
    
    if len(password) < 4:
        return jsonify({'success': False, 'error': 'Password должен быть не менее 4 символов'}), 400
    
    # Проверка существования пользователя
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'error': 'Пользователь уже существует'}), 400
    
    # Создание нового пользователя
    try:
        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return jsonify({
            'success': True,
            'user': {
                'username': new_user.username,
                'id': new_user.id
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
@login_required
def api_logout():
    logout_user()
    return jsonify({'success': True})

@app.route('/api/me')
def api_me():
    if current_user.is_authenticated:
        return jsonify({
            'username': current_user.username,
            'id': current_user.id
        })
    return jsonify({'error': 'Not authenticated'}), 401

# Основная страница
@app.route('/')
def index():
    return render_template('index.html')

# API логи
@app.route('/api/logs')
@login_required
def get_logs():
    query = LogEntry.query
    
    from_date = request.args.get('from')
    to_date = request.args.get('to')
    ip = request.args.get('ip')
    keyword = request.args.get('keyword')
    
    if from_date:
        query = query.filter(LogEntry.request_time >= datetime.fromisoformat(from_date))
    if to_date:
        query = query.filter(LogEntry.request_time <= datetime.fromisoformat(to_date))
    if ip:
        query = query.filter(LogEntry.ip_address == ip)
    if keyword:
        query = query.filter(
            db.or_(
                LogEntry.url.contains(keyword),
                LogEntry.ip_address.contains(keyword),
                LogEntry.user_agent.contains(keyword)
            )
        )
    
    logs = query.order_by(LogEntry.request_time.desc()).limit(100).all()
    
    return jsonify([{
        'id': log.id,
        'ip': log.ip_address,
        'time': log.request_time.isoformat(),
        'method': log.method,
        'url': log.url,
        'status': log.status_code,
        'size': log.response_size
    } for log in logs])

@app.route('/api/logs/group-by-ip')
@login_required
def group_by_ip():
    from_date = request.args.get('from')
    to_date = request.args.get('to')
    
    query = db.session.query(
        LogEntry.ip_address,
        db.func.count(LogEntry.id).label('count')
    )
    
    if from_date:
        query = query.filter(LogEntry.request_time >= datetime.fromisoformat(from_date))
    if to_date:
        query = query.filter(LogEntry.request_time <= datetime.fromisoformat(to_date))
    
    results = query.group_by(LogEntry.ip_address).order_by(db.desc('count')).limit(20).all()
    
    return jsonify([{'ip': r[0], 'count': r[1]} for r in results])

@app.route('/api/logs/group-by-date')
@login_required
def group_by_date():
    from_date = request.args.get('from')
    to_date = request.args.get('to')
    
    query = db.session.query(
        db.func.date(LogEntry.request_time).label('date'),
        db.func.count(LogEntry.id).label('count')
    )
    
    if from_date:
        query = query.filter(LogEntry.request_time >= datetime.fromisoformat(from_date))
    if to_date:
        query = query.filter(LogEntry.request_time <= datetime.fromisoformat(to_date))
    
    results = query.group_by('date').order_by('date').all()
    
    return jsonify([{'date': str(r[0]), 'count': r[1]} for r in results])

@app.route('/api/parse', methods=['POST'])
@login_required
def trigger_parse():
    try:
        count = parse_logs(Config.LOG_DIRECTORY, Config.LOG_FILE_MASK)
        return jsonify({'success': True, 'parsed': count})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/unique-ips')
@login_required
def unique_ips():
    ips = db.session.query(LogEntry.ip_address).distinct().limit(50).all()
    return jsonify([ip[0] for ip in ips])

# Cron парсинг
if Config.CRON_ENABLED:
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        func=lambda: parse_logs(Config.LOG_DIRECTORY, Config.LOG_FILE_MASK),
        trigger='interval',
        minutes=Config.CRON_INTERVAL_MINUTES
    )
    scheduler.start()

if __name__ == '__main__':
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
from AOIDataSystem import app, db, User
from werkzeug.security import generate_password_hash

with app.app_context():
    users = User.query.all()
    for user in users:
        if not user.password_hash.startswith("pbkdf2:sha256:"):
            print(f"加密用户 {user.username} 的密码...")
            user.password_hash = generate_password_hash(user.password_hash)
    db.session.commit()

from flask_sqlalchemy import SQLAlchemy
from flask import Flask
import logging

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'mssql+pyodbc://DESKTOP-U96TGAN\\SQLEXPRESS/smt_data?'
    'driver=ODBC+Driver+17+for+SQL+Server&'
    'trusted_connection=yes'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'test'

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)

print("Testing database connection...")
try:
    with app.app_context():
        # Test connection
        db.engine.connect()
        print("✅ Database connection successful!")
        
        # Test if tables exist
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"✅ Tables in database: {tables}")
        
except Exception as e:
    print(f"❌ Database error: {e}")
    import traceback
    traceback.print_exc()
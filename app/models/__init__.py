# app/__init__.py
from flask import Flask
from flask_cors import CORS
from app.models.student_profile import db
from config.config import config

# 导入路由
from app.routes import student_bp, upload_bp, market_bp

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    CORS(app)
    db.init_app(app)
    
    # 注册蓝图
    app.register_blueprint(upload_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(market_bp)
    
    return app
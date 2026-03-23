# app.py
# Flask 应用主入口（精简版）

from flask import Flask
from flask_cors import CORS
from app.models.student_profile import db
from config.config import config

# 导入路由
from app.routes import student_bp, upload_bp, market_bp


def create_app(config_name='default'):
    """
    应用工厂函数
    创建并配置Flask应用实例
    """
    # 创建Flask应用实例
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 初始化CORS，允许跨域请求
    CORS(app)
    
    # 初始化数据库
    db.init_app(app)
    
    # 注册路由蓝图
    app.register_blueprint(upload_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(market_bp)
    
    return app


if __name__ == '__main__':
    # 创建应用实例
    app = create_app('development')
    
    # 启动开发服务器
    app.run(host='0.0.0.0', port=5000, debug=True)
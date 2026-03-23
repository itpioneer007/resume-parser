# routes/__init__.py
# 路由层初始化文件

from .student_routes import student_bp
from .upload_routes import upload_bp
from .market_routes import market_bp

__all__ = ['student_bp', 'upload_bp', 'market_bp']
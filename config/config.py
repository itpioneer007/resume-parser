# 项目配置文件
# 用于存储数据库连接配置、应用密钥、OpenAI API 配置等

import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()
ZHIPU_API_KEY = 'e08d5ee407aa4e00be732bac3fd6cc55.tVcnVkxi5Xa0qDIq'  # 替换成你的
ZHIPU_API_URL = 'https://open.bigmodel.cn/api/paas/v4/chat/completions'
# Flask 应用配置
class Config:
    # Flask 秘钥 - 用于会话加密， 生产环境请使用复杂的随机字符串
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # 数据库配置 - 使用 SQLite
    SQLALCHEMY_DATABASE_URI = 'sqlite:///resume_parser.db'
    
    # OpenAI API 配置
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    # 文件上传配置
    UPLOAD_FOLDER = 'uploads'  # 上传文件保存目录
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大上传文件大小: 16MB
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}  # 允许的文件类型

# 开发环境配置
class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

# 生产环境配置
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

# 测试环境配置
class TestingConfig(Config):
    DEBUG = True
    TESTING = True

# 根据环境变量选择配置类
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
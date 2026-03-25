# main.py
# FastAPI 应用入口
from dotenv import load_dotenv

#加载环境变量
load_dotenv()

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger

from config.settings import settings
from app.models.database import init_db
from app.api.v1 import api_router




# 配置日志
logger.remove()
logger.add(
    settings.LOG_FILE,
    rotation="10 MB",
    retention="7 days",
    level=settings.LOG_LEVEL
)
logger.add(sys.stdout, level=settings.LOG_LEVEL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    
    启动时:
    1. 初始化数据库
    2. 加载市场数据缓存
    
    关闭时:
    1. 清理资源
    """
    # 启动
    logger.info("🚀 正在启动应用...")
    await init_db()
    logger.info("✅ 数据库初始化完成")
    
    # 预加载市场数据
    from app.services.market_service import market_service
    market_service.get_job_profiles()
    logger.info("✅ 市场数据预加载完成")
    
    yield
    
    # 关闭
    logger.info("🛑 应用正在关闭...")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["根路径"])
async def root():
    """根路径 - 返回应用信息"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "docs_url": "/docs",
        "redoc_url": "/redoc"
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查接口"""
    return {
        "code": 200,
        "message": "服务正常运行",
        "data": {
            "status": "healthy",
            "version": settings.APP_VERSION
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"🚀 启动服务器: {settings.HOST}:{settings.PORT}")
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )

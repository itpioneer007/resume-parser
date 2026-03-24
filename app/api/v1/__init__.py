# app/api/v1/__init__.py
# API V1 路由聚合

from fastapi import APIRouter

from app.api.v1 import upload, students, market, career

api_router = APIRouter()

# 注册各模块路由
api_router.include_router(upload.router, tags=["上传"])
api_router.include_router(students.router, prefix="/students", tags=["学生"])
api_router.include_router(market.router, tags=["市场数据"])
api_router.include_router(career.router, tags=["职业路径"])

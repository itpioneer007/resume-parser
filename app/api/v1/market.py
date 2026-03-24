# app/api/v1/market.py
# 市场数据 API

from fastapi import APIRouter, Query
from typing import Optional
from loguru import logger

from app.models.schemas import MarketDataResponse, ResponseBase
from app.services.market_service import market_service

router = APIRouter()


@router.get("/market-data", response_model=MarketDataResponse)
async def get_market_data():
    """
    获取市场岗位数据
    
    返回所有岗位的画像信息
    """
    logger.info("【市场数据】获取岗位列表")
    
    jobs = market_service.get_job_profiles()
    
    # 计算统计信息
    total = len(jobs)
    categories = set(job.get('category', '其他') for job in jobs)
    
    logger.info(f"【市场数据】返回 {total} 个岗位, {len(categories)} 个分类")
    
    return MarketDataResponse(
        code=200,
        message="查询成功",
        data={
            "total": total,
            "categories": list(categories),
            "jobs": jobs
        }
    )


@router.get("/market-statistics", response_model=ResponseBase)
async def get_market_statistics():
    """
    获取市场数据统计
    
    包括各维度的平均值、分布等
    """
    logger.info("【市场统计】获取统计数据")
    
    jobs = market_service.get_job_profiles()
    
    if not jobs:
        return ResponseBase(
            code=200,
            message="查询成功",
            data={"message": "暂无市场数据"}
        )
    
    # 计算各维度平均值
    dimensions = market_service.DIMENSIONS
    statistics = {}
    
    for dim in dimensions:
        values = [job.get('scores', {}).get(dim, 50) for job in jobs]
        statistics[dim] = {
            "average": round(sum(values) / len(values), 2),
            "min": round(min(values), 2),
            "max": round(max(values), 2)
        }
    
    return ResponseBase(
        code=200,
        message="查询成功",
        data={
            "total_jobs": len(jobs),
            "dimensions": statistics
        }
    )

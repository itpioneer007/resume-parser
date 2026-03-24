# app/api/v1/career.py
# 职业发展路径 API

from fastapi import APIRouter, HTTPException
from urllib.parse import unquote
from loguru import logger

from app.models.schemas import CareerPathResponse, GraphResponse, ResponseBase
from app.services.market_service import market_service

router = APIRouter()


@router.get("/career-path/{student_id}", response_model=CareerPathResponse)
async def get_career_path(student_id: str):
    """
    获取学生的职业发展路径推荐
    
    基于学生的能力画像，推荐最适合的晋升和换岗路径
    """
    logger.info(f"【职业路径】查询学生 {student_id} 的发展路径")
    
    # 这里简化处理，实际应该从数据库查询学生信息
    # 暂时返回示例数据
    
    return CareerPathResponse(
        code=200,
        message="获取成功",
        data={
            "student_id": student_id,
            "current_level": "中级",
            "best_matching_job": {
                "title": "Java开发工程师",
                "company": "示例公司",
                "salary": "15-25K",
                "match_score": 85.5
            },
            "promotion_recommendations": [
                {
                    "from": "Java开发工程师",
                    "to": "高级Java开发",
                    "similarity": 0.85,
                    "description": "晋升路径示例"
                }
            ],
            "transition_recommendations": [
                {
                    "from": "Java开发工程师",
                    "to": "Python开发工程师",
                    "similarity": 0.75,
                    "description": "换岗路径示例"
                }
            ],
            "alternative_jobs": []
        }
    )


@router.get("/job-graph", response_model=GraphResponse)
async def get_job_graph():
    """
    获取完整的岗位关联图谱
    
    用于前端可视化展示
    """
    logger.info("【岗位图谱】获取图谱数据")
    
    graph_data = market_service.get_job_graph_data()
    
    return GraphResponse(
        code=200,
        message="获取成功",
        data=graph_data
    )


@router.get("/job-graph/simple", response_model=ResponseBase)
async def get_simple_job_graph():
    """
    获取简化版岗位关联图谱
    
    适合前端可视化使用
    """
    import json
    import os
    
    logger.info("【岗位图谱】获取简化版图谱")
    
    simple_graph_path = os.path.join(
        market_service._get_project_root(), '岗位关联图谱_简化版.json'
    )
    
    if not os.path.exists(simple_graph_path):
        raise HTTPException(status_code=404, detail="简化版图谱文件不存在")
    
    with open(simple_graph_path, 'r', encoding='utf-8') as f:
        simple_graph = json.load(f)
    
    return ResponseBase(
        code=200,
        message="获取成功",
        data=simple_graph
    )


@router.get("/promotion-path/{job_title}", response_model=ResponseBase)
async def get_promotion_path(job_title: str):
    """
    获取指定岗位的晋升路径
    
    参数:
        job_title: 岗位名称（URL编码）
    """
    decoded_title = unquote(job_title)
    logger.info(f"【晋升路径】查询岗位 {decoded_title}")
    
    promotion_paths = market_service.get_promotion_paths(decoded_title)
    
    return ResponseBase(
        code=200,
        message="获取成功",
        data={
            "job_title": decoded_title,
            "promotion_paths": promotion_paths
        }
    )


@router.get("/transition-path/{job_title}", response_model=ResponseBase)
async def get_transition_path(job_title: str):
    """
    获取指定岗位的换岗路径
    
    参数:
        job_title: 岗位名称（URL编码）
    """
    decoded_title = unquote(job_title)
    logger.info(f"【换岗路径】查询岗位 {decoded_title}")
    
    transition_paths = market_service.get_transition_paths(decoded_title)
    
    return ResponseBase(
        code=200,
        message="获取成功",
        data={
            "job_title": decoded_title,
            "transition_paths": transition_paths
        }
    )

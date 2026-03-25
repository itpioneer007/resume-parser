
# app/api/v1/students.py
# 学生管理 API

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import Optional
from loguru import logger

from app.models.database import get_db
from app.models.student import StudentProfile
from app.models.schemas import StudentResponse, StudentListResponse, ResponseBase, StudentManualCreate
from app.services.scoring_service import scoring_service
from app.services.market_service import market_service
from app.services.ai_service import ai_service

router = APIRouter()


@router.get("/students", response_model=StudentListResponse)
async def list_students(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取学生列表
    
    支持分页查询
    """
    logger.info(f"【学生列表】查询: page={page}, page_size={page_size}")
    
    # 计算偏移量
    offset = (page - 1) * page_size
    
    # 查询总数
    count_result = await db.execute(select(func.count()).select_from(StudentProfile))
    total = count_result.scalar()
    
    # 查询数据
    result = await db.execute(
        select(StudentProfile)
        .order_by(desc(StudentProfile.created_at))
        .offset(offset)
        .limit(page_size)
    )
    students = result.scalars().all()
    
    logger.info(f"【学生列表】返回 {len(students)} 条记录, 总计 {total} 条")
    
    return StudentListResponse(
        code=200,
        message="查询成功",
        data={
            "total": total,
            "page": page,
            "page_size": page_size,
            "students": [s.to_dict() for s in students]
        }
    )


@router.get("/student/{student_id}", response_model=ResponseBase)
async def get_student(
    student_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    获取单个学生详情
    
    包括基本信息、能力评分、完整度、竞争力
    """
    logger.info(f"【学生详情】查询: student_id={student_id}")
    
    result = await db.execute(
        select(StudentProfile).where(StudentProfile.student_id == student_id)
    )
    student = result.scalar_one_or_none()
    
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    return ResponseBase(
        code=200,
        message="查询成功",
        data=student.to_dict()
    )


@router.delete("/student/{student_id}", response_model=ResponseBase)
async def delete_student(
    student_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    删除学生记录
    """
    logger.info(f"【删除学生】student_id={student_id}")
    
    result = await db.execute(
        select(StudentProfile).where(StudentProfile.student_id == student_id)
    )
    student = result.scalar_one_or_none()
    
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    await db.delete(student)
    await db.commit()
    
    logger.info(f"【删除学生】成功: student_id={student_id}")
    
    return ResponseBase(
        code=200,
        message="删除成功"
    )


@router.post("/student/manual", response_model=ResponseBase)
async def create_student_manual(
    data: StudentManualCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    手动填写学生简历（不通过文件上传）
    
    学生填写简历文本内容，系统自动调用AI分析并生成10维度评分
    
    必填字段：
    - student_id: 学号
    - name: 姓名
    - resume_content: 简历内容（文本形式）
    
    系统会自动：
    1. 调用AI分析简历内容
    2. 生成10维度评分
    3. 计算完整度和竞争力
    """
    logger.info(f"【手动填写】创建学生: student_id={data.student_id}, name={data.name}")
    logger.info(f"【手动填写】简历内容长度: {len(data.resume_content)} 字符")
    
    # 检查学号是否已存在
    result = await db.execute(
        select(StudentProfile).where(StudentProfile.student_id == data.student_id)
    )
    existing = result.scalar_one_or_none()
    
    # 调用AI分析简历内容
    logger.info("【手动填写】正在调用AI分析简历...")
    scores = await ai_service.parse_resume(data.resume_content)
    logger.info(f"【手动填写】AI分析完成: {scores}")
    
    # 计算完整度
    completeness = scoring_service.calculate_completeness(scores)
    
    # 计算竞争力
    all_jobs = market_service.get_job_profiles()
    competitiveness_result = scoring_service.calculate_competitiveness(scores, all_jobs)
    competitiveness = competitiveness_result['competitiveness']
    
    if existing:
        # 更新现有记录
        existing.name = data.name
        existing.completeness = completeness
        existing.competitiveness = competitiveness
        existing.text_extracted = True
        existing.text_length = len(data.resume_content)
        
        # 更新评分
        for dim, score in scores.items():
            setattr(existing, dim, score)
        
        await db.commit()
        await db.refresh(existing)
        
        logger.info(f"【手动填写】更新成功: student_id={data.student_id}")
        
        return ResponseBase(
            code=200,
            message="更新成功",
            data={
                "student_id": data.student_id,
                "name": data.name,
                "resume_content_length": len(data.resume_content),
                "scores": scores,
                "completeness": completeness,
                "competitiveness": competitiveness,
                "competitiveness_analysis": competitiveness_result,
                "career_path_url": f"/api/v1/career-path/{data.student_id}",
                "is_update": True
            }
        )
    else:
        # 创建新记录
        student = StudentProfile(
            student_id=data.student_id,
            name=data.name,
            file_path=None,
            original_filename=None,
            file_size=0,
            text_extracted=True,
            text_length=len(data.resume_content),
            completeness=completeness,
            competitiveness=competitiveness,
            **scores
        )
        
        db.add(student)
        await db.commit()
        await db.refresh(student)
        
        logger.info(f"【手动填写】创建成功: student_id={data.student_id}")
        
        return ResponseBase(
            code=200,
            message="创建成功",
            data={
                "student_id": data.student_id,
                "name": data.name,
                "resume_content_length": len(data.resume_content),
                "scores": scores,
                "completeness": completeness,
                "competitiveness": competitiveness,
                "competitiveness_analysis": competitiveness_result,
                "career_path_url": f"/api/v1/career-path/{data.student_id}",
                "is_update": False
            }
        )

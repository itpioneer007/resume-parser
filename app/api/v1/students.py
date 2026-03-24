# app/api/v1/students.py
# 学生管理 API

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import Optional
from loguru import logger

from app.models.database import get_db
from app.models.student import StudentProfile
from app.models.schemas import StudentResponse, StudentListResponse, ResponseBase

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

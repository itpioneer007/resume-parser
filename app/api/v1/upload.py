# app/api/v1/upload.py
# 文件上传 API

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.models.database import get_db
from app.models.student import StudentProfile
from app.models.schemas import UploadResponse
from app.services.file_service import file_service
from app.services.ai_service import ai_service
from app.services.scoring_service import scoring_service
from app.services.market_service import market_service

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_resume(
    resume: UploadFile = File(..., description="简历文件 (PDF/DOCX/TXT/图片)"),
    student_id: str = Form(..., description="学号"),
    name: str = Form(..., description="姓名"),
    db: AsyncSession = Depends(get_db)
):
    """
    上传简历文件
    
    支持格式: PDF, Word, TXT, 图片
    
    流程:
    1. 验证文件格式和大小
    2. 保存文件到服务器
    3. 提取文本内容
    4. AI 解析能力维度
    5. 计算完整度和竞争力
    6. 保存到数据库
    """
    logger.info(f"【上传】开始处理: student_id={student_id}, name={name}, file={resume.filename}")
    
    # 1. 验证文件
    file_content = await resume.read()
    is_valid, error_msg = file_service.validate_file(resume.filename, len(file_content))
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # 2. 生成文件名并保存
    new_filename = file_service.generate_filename(student_id, resume.filename)
    file_path = await file_service.save_file(file_content, new_filename)
    logger.info(f"【上传】文件已保存: {file_path}")
    
    # 3. 提取文本
    resume_text = await file_service.extract_text(file_path)
    logger.info(f"【上传】文本提取完成: 长度={len(resume_text)}")
    
    # 4. AI 解析
    scores = await ai_service.parse_resume(resume_text)
    logger.info(f"【上传】AI 解析完成: {scores}")
    
    # 5. 计算完整度
    completeness = scoring_service.calculate_completeness(scores)
    
    # 6. 计算竞争力
    all_jobs = market_service.get_job_profiles()
    competitiveness_result = scoring_service.calculate_competitiveness(scores, all_jobs)
    competitiveness = competitiveness_result['competitiveness']
    
    logger.info(f"【上传】评分完成: 完整度={completeness}, 竞争力={competitiveness}")
    
    # 7. 检查是否已存在
    from sqlalchemy import select
    result = await db.execute(select(StudentProfile).where(StudentProfile.student_id == student_id))
    existing = result.scalar_one_or_none()
    
    is_update = existing is not None
    
    if existing:
        # 更新现有记录
        existing.name = name
        existing.file_path = file_path
        existing.original_filename = resume.filename
        existing.file_size = len(file_content)
        existing.text_extracted = len(resume_text) > 0
        existing.text_length = len(resume_text)
        existing.completeness = completeness
        existing.competitiveness = competitiveness
        
        # 更新评分
        for dim, score in scores.items():
            setattr(existing, dim, score)
        
        student = existing
        logger.info(f"【上传】更新现有记录: student_id={student_id}")
    else:
        # 创建新记录
        student = StudentProfile(
            student_id=student_id,
            name=name,
            file_path=file_path,
            original_filename=resume.filename,
            file_size=len(file_content),
            text_extracted=len(resume_text) > 0,
            text_length=len(resume_text),
            completeness=completeness,
            competitiveness=competitiveness,
            **scores
        )
        db.add(student)
        logger.info(f"【上传】创建新记录: student_id={student_id}")
    
    await db.commit()
    await db.refresh(student)
    
    logger.info(f"【上传】处理完成: student_id={student_id}")
    
    return UploadResponse(
        code=200,
        message="上传成功" if not is_update else "更新成功",
        data={
            "file_path": file_path,
            "filename": new_filename,
            "original_filename": resume.filename,
            "student_id": student_id,
            "name": name,
            "file_size": len(file_content),
            "text_extracted": len(resume_text) > 0,
            "text_length": len(resume_text),
            "scores": scores,
            "completeness": completeness,
            "competitiveness": competitiveness,
            "competitiveness_analysis": competitiveness_result,
            "career_path_url": f"/api/v1/career-path/{student_id}",
            "is_update": is_update
        }
    )

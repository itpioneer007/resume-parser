# app/models/student.py
# SQLAlchemy 学生模型 - 适配 FastAPI 异步

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, func
from app.models.database import Base


class StudentProfile(Base):
    """学生画像数据库模型"""
    
    __tablename__ = 'student_profile'
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 基本信息
    student_id = Column(String(50), unique=True, nullable=False, index=True, comment='学号')
    name = Column(String(50), nullable=False, comment='姓名')
    
    # 文件信息
    file_path = Column(String(500), nullable=True, comment='简历文件路径')
    original_filename = Column(String(200), nullable=True, comment='原始文件名')
    file_size = Column(Integer, default=0, comment='文件大小(字节)')
    
    # 文本信息
    text_extracted = Column(Boolean, default=False, comment='是否提取到文本')
    text_length = Column(Integer, default=0, comment='文本长度')
    
    # AI评分信息（使用中文维度名作为数据库字段）
    专业技能 = Column(Integer, default=50, comment='专业技能评分')
    证书要求 = Column(Integer, default=50, comment='证书评分')
    创新能力 = Column(Integer, default=50, comment='创新能力评分')
    学习能力 = Column(Integer, default=50, comment='学习能力评分')
    抗压能力 = Column(Integer, default=50, comment='抗压能力评分')
    沟通能力 = Column(Integer, default=50, comment='沟通能力评分')
    实习能力 = Column(Integer, default=50, comment='实习能力评分')
    团队协作 = Column(Integer, default=50, comment='团队协作评分')
    项目管理 = Column(Integer, default=50, comment='项目管理评分')
    数据分析 = Column(Integer, default=50, comment='数据分析评分')
    
    # 分析结果
    completeness = Column(Float, default=0.0, comment='完整度')
    competitiveness = Column(Float, default=0.0, comment='竞争力')
    
    # 时间戳
    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment='更新时间')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.name,
            'file_path': self.file_path,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'text_extracted': self.text_extracted,
            'text_length': self.text_length,
            'scores': {
                '专业技能': self.专业技能,
                '证书要求': self.证书要求,
                '创新能力': self.创新能力,
                '学习能力': self.学习能力,
                '抗压能力': self.抗压能力,
                '沟通能力': self.沟通能力,
                '实习能力': self.实习能力,
                '团队协作': self.团队协作,
                '项目管理': self.项目管理,
                '数据分析': self.数据分析
            },
            'completeness': self.completeness,
            'competitiveness': self.competitiveness,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f"<StudentProfile(id={self.id}, student_id='{self.student_id}', name='{self.name}')>"

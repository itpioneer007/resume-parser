# models/student_profile.py
# 学生画像数据模型
# 使用 SQLAlchemy ORM 定义数据库表结构

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# 创建数据库实例
db = SQLAlchemy()


class StudentProfile(db.Model):
    """
    学生画像表
    存储学生的基本信息、简历信息和AI评分
    """
    
    # 主键ID
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键ID')
    
    # 学生基本信息
    student_id = db.Column(db.String(50), nullable=False, unique=True, comment='学号')
    name = db.Column(db.String(100), nullable=False, comment='姓名')
    
    # 文件信息
    file_path = db.Column(db.String(255), nullable=False, comment='文件保存路径')
    original_filename = db.Column(db.String(255), nullable=False, comment='原始文件名')
    file_size = db.Column(db.Integer, nullable=False, comment='文件大小(字节)')
    
    # 文本提取信息
    text_extracted = db.Column(db.Boolean, default=False, comment='是否成功提取文本')
    text_length = db.Column(db.Integer, default=0, comment='提取的文本长度')
    
    # AI评分信息（使用中文维度名作为数据库字段）
    专业技能 = db.Column(db.Integer, default=50, comment='专业技能评分')
    证书要求 = db.Column(db.Integer, default=50, comment='证书评分')
    创新能力 = db.Column(db.Integer, default=50, comment='创新能力评分')
    学习能力 = db.Column(db.Integer, default=50, comment='学习能力评分')
    抗压能力 = db.Column(db.Integer, default=50, comment='抗压能力评分')
    沟通能力 = db.Column(db.Integer, default=50, comment='沟通能力评分')
    实习能力 = db.Column(db.Integer, default=50, comment='实习能力评分')
    团队协作 = db.Column(db.Integer, default=50, comment='团队协作评分')
    项目管理 = db.Column(db.Integer, default=50, comment='项目管理评分')
    数据分析 = db.Column(db.Integer, default=50, comment='数据分析评分')
    
    # 画像分析信息
    completeness = db.Column(db.Float, default=0.0, comment='画像完整度')
    competitiveness = db.Column(db.Float, default=0.0, comment='竞争力评分')
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    def __repr__(self):
        """
        对象的字符串表示
        用于调试和日志输出
        """
        return f'<StudentProfile {self.student_id} - {self.name}>'
    
    def to_dict(self):
        """
        将对象转换为字典
        用于JSON序列化
        """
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
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }

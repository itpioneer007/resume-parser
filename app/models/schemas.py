# app/models/schemas.py
# Pydantic 数据模型 - 用于请求/响应验证

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== 基础响应模型 ====================

class ResponseBase(BaseModel):
    """基础响应模型"""
    code: int = Field(default=200, description="状态码")
    message: str = Field(default="success", description="消息")


# ==================== 学生相关模型 ====================

class StudentBase(BaseModel):
    """学生基础信息"""
    student_id: str = Field(..., description="学号", min_length=1, max_length=50)
    name: str = Field(..., description="姓名", min_length=1, max_length=50)


class StudentCreate(StudentBase):
    """创建学生请求"""
    pass


class StudentManualCreate(BaseModel):
    """手动填写学生简历请求（不通过文件上传）
    
    学生填写简历文本内容，系统自动调用AI分析并生成10维度评分
    """
    student_id: str = Field(..., description="学号（必填）", min_length=1, max_length=50)
    name: str = Field(..., description="姓名（必填）", min_length=1, max_length=50)
    resume_content: str = Field(..., description="简历内容（必填）", min_length=10, max_length=10000)


class StudentScores(BaseModel):
    """学生能力评分"""
    专业技能: int = Field(default=50, ge=0, le=100)
    证书要求: int = Field(default=50, ge=0, le=100)
    创新能力: int = Field(default=50, ge=0, le=100)
    学习能力: int = Field(default=50, ge=0, le=100)
    抗压能力: int = Field(default=50, ge=0, le=100)
    沟通能力: int = Field(default=50, ge=0, le=100)
    实习能力: int = Field(default=50, ge=0, le=100)
    团队协作: int = Field(default=50, ge=0, le=100)
    项目管理: int = Field(default=50, ge=0, le=100)
    数据分析: int = Field(default=50, ge=0, le=100)


class StudentResponse(StudentBase):
    """学生响应数据"""
    id: int
    file_path: Optional[str] = None
    original_filename: Optional[str] = None
    file_size: int = 0
    text_extracted: bool = False
    text_length: int = 0
    completeness: float = 0.0
    competitiveness: float = 0.0
    scores: StudentScores
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StudentListResponse(ResponseBase):
    """学生列表响应"""
    data: Dict[str, Any]


# ==================== 上传相关模型 ====================

class UploadResponse(ResponseBase):
    """上传响应"""
    data: Dict[str, Any]


# ==================== 市场数据相关模型 ====================

class MarketDataResponse(ResponseBase):
    """市场数据响应"""
    data: Dict[str, Any]


class JobProfile(BaseModel):
    """岗位画像"""
    job_id: str
    job_title: str
    company: str
    salary: str
    category: str
    scores: Dict[str, float]


# ==================== 职业路径相关模型 ====================

class CareerPathRecommendation(BaseModel):
    """职业路径推荐"""
    from_job: str = Field(..., alias="from")
    to_job: str = Field(..., alias="to")
    similarity: float
    description: str
    
    class Config:
        populate_by_name = True


class CareerPathResponse(ResponseBase):
    """职业路径响应"""
    data: Dict[str, Any]


# ==================== 图谱相关模型 ====================

class GraphNode(BaseModel):
    """图谱节点"""
    id: str
    name: str
    category: str
    value: int = 10


class GraphEdge(BaseModel):
    """图谱边"""
    source: str
    target: str
    type: str
    similarity: float


class GraphData(BaseModel):
    """图谱数据"""
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    categories: List[str]


class GraphResponse(ResponseBase):
    """图谱响应"""
    data: GraphData


# ==================== 竞争力分析相关模型 ====================

class CompetitivenessAnalysis(BaseModel):
    """竞争力分析"""
    competitiveness: float
    percentile_score: float
    matching_score: float
    advantage_score: float
    advantages: List[Dict[str, Any]]
    top_matching_jobs: List[Dict[str, Any]]


# ==================== 健康检查模型 ====================

class HealthCheckResponse(ResponseBase):
    """健康检查响应"""
    data: Dict[str, Any]

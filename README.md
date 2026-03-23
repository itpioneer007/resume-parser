# 学生简历解析模块

> 基于 Flask 的学生简历上传、解析和竞争力分析系统

## 📋 项目简介

本模块实现以下功能：

- 📄 简历文件上传（支持 PDF、Word、图片、TXT）
- 🤖 AI 智能解析（集成智谱 AI）
- 📊 10 维度能力画像生成
- 🎯 完整度和竞争力计算
- 💼 市场岗位数据对比（支持一万条岗位数据）

## 🚀 快速开始

### 1. 环境要求

- Python 3.9+
- 智谱 AI API Key

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env`，填入你的 API Key：

```bash
ZHIPU_API_KEY=your_api_key_here
```

### 4. 初始化数据库

```bash
python init_db.py
```

### 5. 启动服务

```bash
python app.py
```

服务将在 http://127.0.0.1:5000 运行

## 📡 API 接口

### 上传简历

```http
POST /upload
Content-Type: multipart/form-data

参数：
- resume: 文件 (PDF/Word/图片/TXT)
- student_id: 学号
- name: 姓名
```

**返回示例：**

```json
{
  "code": 200,
  "message": "上传成功",
  "data": {
    "student_id": "2024001",
    "name": "张三",
    "scores": {
      "专业技能": 75,
      "证书要求": 60,
      "创新能力": 70,
      "学习能力": 80,
      "抗压能力": 65,
      "沟通能力": 72,
      "实习能力": 68,
      "团队协作": 78,
      "项目管理": 55,
      "数据分析": 70
    },
    "completeness": 1.0,
    "competitiveness": 82.5,
    "competitiveness_analysis": {
      "percentile_score": 85.2,
      "matching_score": 78.5,
      "advantage_score": 88.0,
      "advantages": [...],
      "top_matching_jobs": [...]
    }
  }
}
```

### 查询学生

```http
GET /api/student/{student_id}
```

### 获取市场数据

```http
GET /api/market-data
```

## 📁 项目结构

```
resume_parser/
├── app/
│   ├── models/          # 数据库模型
│   ├── routes/          # API 路由
│   ├── services/        # 业务逻辑
│   └── utils/           # 工具函数
├── config/              # 配置文件
├── docs/                # 文档
├── uploads/             # 上传文件存储
├── logs/                # 日志文件
├── app.py               # 应用入口
├── init_db.py           # 数据库初始化
└── requirements.txt     # 依赖列表
```

## 🔧 核心功能

### 1. 简历解析

- 支持 PDF、DOCX、TXT、图片格式
- OCR 文字识别（图片简历）
- AI 智能提取能力维度

### 2. 能力画像

10 个维度评分：

- 专业技能、证书要求、创新能力
- 学习能力、抗压能力、沟通能力
- 实习能力、团队协作、项目管理、数据分析

### 3. 竞争力算法

基于一万条岗位数据的综合算法：

- **分位数排名** (40%)：学生在市场中的位置
- **岗位匹配度** (40%)：与岗位的相似程度
- **优势维度** (20%)：市场稀缺性分析

## 👥 协作说明

### 队友如何查看代码

**方法一：直接查看（推荐）**

1. 访问 GitHub 仓库链接
2. 在线浏览所有代码文件
3. 查看提交历史和修改记录

**方法二：下载到本地**

```bash
git clone <仓库地址>
cd resume_parser
pip install -r requirements.txt
python app.py
```

**方法三：只调用 API**
队友无需下载代码，直接调用你的服务：

```python
import requests

url = "http://你的IP:5000/upload"
files = {'resume': open('简历.pdf', 'rb')}
data = {'student_id': '2024001', 'name': '张三'}
response = requests.post(url, files=files, data=data)
print(response.json())
```

## 📝 更新日志

- 2024-03-23: 实现综合竞争力算法（分位数+匹配度+优势维度）
- 2024-03-20: 支持一万条岗位数据缓存
- 2024-03-19: 完成基础功能（上传、解析、评分）

## 📧 联系方式

如有问题，请联系模块负责人

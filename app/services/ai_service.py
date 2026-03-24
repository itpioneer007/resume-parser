# app/services/ai_service.py
# AI 服务 - 调用智谱 AI 解析简历

import json
import re
from typing import Dict, Any, Optional
from loguru import logger
from config.settings import settings


class AIService:
    """AI 服务类"""
    
    def __init__(self):
        self.client = None
        self.available = False
        self._init_client()
    
    def _init_client(self):
        """初始化 AI 客户端"""
        try:
            from zhipuai import ZhipuAI
            if settings.ZHIPU_API_KEY:
                self.client = ZhipuAI(api_key=settings.ZHIPU_API_KEY)
                self.available = True
                logger.info("✅ 智谱 AI 客户端初始化成功")
            else:
                logger.warning("⚠️ 未配置 ZHIPU_API_KEY，将使用模拟数据")
        except ImportError:
            logger.warning("⚠️ 未安装 zhipuai 包，将使用模拟数据")
        except Exception as e:
            logger.error(f"❌ 智谱 AI 初始化失败: {e}")
    
    async def parse_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        解析简历文本，提取能力维度
        
        Args:
            resume_text: 简历文本内容
            
        Returns:
            包含10个维度评分的字典
        """
        if not self.available or not self.client:
            logger.warning("⚠️ AI 服务不可用，使用模拟数据")
            return self._generate_mock_scores()
        
        try:
            # 构建提示词
            prompt = self._build_prompt(resume_text)
            
            # 调用智谱 AI
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[
                    {"role": "system", "content": "你是一个专业的简历分析助手。请根据简历内容，对候选人的各项能力进行评分。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            # 解析响应
            content = response.choices[0].message.content
            scores = self._parse_response(content)
            
            logger.info(f"✅ AI 解析成功: {scores}")
            return scores
            
        except Exception as e:
            logger.error(f"❌ AI 解析失败: {e}")
            return self._generate_mock_scores()
    
    def _build_prompt(self, resume_text: str) -> str:
        """构建提示词"""
        return f"""
请分析以下简历，对候选人的10个能力维度进行评分（0-100分）。

评分维度：
1. 专业技能 - 专业知识和技能水平
2. 证书要求 - 相关证书和资质
3. 创新能力 - 创新思维和解决问题的能力
4. 学习能力 - 学习新知识和技能的能力
5. 抗压能力 - 应对压力和挑战的能力
6. 沟通能力 - 口头和书面沟通能力
7. 实习能力 - 实习经历和实践经验
8. 团队协作 - 团队合作能力
9. 项目管理 - 项目规划和管理能力
10. 数据分析 - 数据处理和分析能力

请以JSON格式返回评分结果：
{{
    "专业技能": 85,
    "证书要求": 70,
    "创新能力": 75,
    "学习能力": 80,
    "抗压能力": 78,
    "沟通能力": 82,
    "实习能力": 65,
    "团队协作": 88,
    "项目管理": 72,
    "数据分析": 76
}}

简历内容：
{resume_text[:3000]}  # 限制长度避免超出token限制
"""
    
    def _parse_response(self, content: str) -> Dict[str, int]:
        """解析 AI 响应"""
        try:
            # 尝试提取 JSON
            json_match = re.search(r'\{[^}]+\}', content, re.DOTALL)
            if json_match:
                scores = json.loads(json_match.group())
                # 确保所有维度都有值
                dimensions = ['专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
                             '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析']
                for dim in dimensions:
                    if dim not in scores:
                        scores[dim] = 50
                    else:
                        scores[dim] = max(0, min(100, int(scores[dim])))
                return scores
        except Exception as e:
            logger.error(f"解析 AI 响应失败: {e}")
        
        return self._generate_mock_scores()
    
    def _generate_mock_scores(self) -> Dict[str, int]:
        """生成模拟评分数据"""
        import random
        random.seed(42)  # 固定种子保证可重复
        
        dimensions = ['专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
                     '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析']
        
        return {dim: random.randint(50, 90) for dim in dimensions}


# 创建全局 AI 服务实例
ai_service = AIService()

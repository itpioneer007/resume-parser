# services/ai_service.py
# AI解析服务

import json

# 尝试导入智谱AI SDK
try:
    from zhipuai import ZhipuAI
    ZHIPU_AI_AVAILABLE = True
except ImportError:
    ZHIPU_AI_AVAILABLE = False


# 默认评分（使用中文维度名）
DEFAULT_SCORES = {
    '专业技能': 50,
    '证书要求': 50,
    '创新能力': 50,
    '学习能力': 50,
    '抗压能力': 50,
    '沟通能力': 50,
    '实习能力': 50,
    '团队协作': 50,
    '项目管理': 50,
    '数据分析': 50
}


class AIService:
    """AI解析服务类"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.client = None
        if ZHIPU_AI_AVAILABLE and api_key:
            self.client = ZhipuAI(api_key=api_key)
    
    def parse_resume(self, resume_text):
        """
        调用智谱AI解析简历，返回10个维度评分
        """
        if not ZHIPU_AI_AVAILABLE:
            print("智谱AI SDK未安装，返回默认评分")
            return DEFAULT_SCORES.copy()
        
        if not self.api_key:
            print("未配置智谱AI API密钥，返回默认评分")
            return DEFAULT_SCORES.copy()
        
        if not resume_text:
            print("简历文本为空，返回默认评分")
            return DEFAULT_SCORES.copy()
        
        prompt = self._build_prompt(resume_text)
        
        try:
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[
                    {"role": "system", "content": "你是一个专业的HR评分助手，只返回JSON格式的评分结果。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content
            scores = self._parse_response(ai_response)
            return scores
            
        except Exception as e:
            print(f"调用AI解析简历时出错: {str(e)}")
            return DEFAULT_SCORES.copy()
    
    def convert_requirements(self, requirements_text):
        """
        将岗位要求转换为10个维度评分
        """
        if not ZHIPU_AI_AVAILABLE:
            return DEFAULT_SCORES.copy()
        
        if not self.api_key:
            return DEFAULT_SCORES.copy()
        
        prompt = self._build_requirements_prompt(requirements_text)
        
        try:
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[
                    {"role": "system", "content": "你是一个专业的HR分析助手，只返回JSON格式的评分结果。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content
            scores = self._parse_response(ai_response)
            return scores
            
        except Exception as e:
            print(f"调用AI转换岗位要求时出错: {str(e)}")
            return DEFAULT_SCORES.copy()
    
    def _build_prompt(self, resume_text):
        """构建简历解析提示词"""
        return f"""你是一个资深HR，拥有10年招聘经验，擅长从简历中评估候选人的综合能力。

请根据以下简历内容，对候选人进行10个维度的评分（0-100分）：

简历内容：
{resume_text}

评分维度说明：
1. 专业技能：评估技术栈深度、编程语言掌握程度
2. 证书要求：评估专业证书、资格认证
3. 创新能力：评估创新项目、专利、技术突破
4. 学习能力：评估学历背景、自学能力
5. 抗压能力：评估高压环境工作经历
6. 沟通能力：评估团队协作、演讲能力
7. 实习能力：评估实习经历的数量和质量
8. 团队协作：评估团队项目经历
9. 项目管理：评估管理经验
10. 数据分析：评估数据分析能力

请只返回以下JSON格式：
{{
    "专业技能": 分数,
    "证书要求": 分数,
    "创新能力": 分数,
    "学习能力": 分数,
    "抗压能力": 分数,
    "沟通能力": 分数,
    "实习能力": 分数,
    "团队协作": 分数,
    "项目管理": 分数,
    "数据分析": 分数
}}"""
    
    def _build_requirements_prompt(self, requirements_text):
        """构建岗位要求转换提示词"""
        return f"""你是一个资深HR，擅长分析岗位要求并转化为能力评分。

请根据以下岗位要求，评估该岗位对候选人的10个维度要求（0-100分）：

岗位要求：
{requirements_text}

评分维度说明：
1. 专业技能
2. 证书要求
3. 创新能力
4. 学习能力
5. 抗压能力
6. 沟通能力
7. 实习能力
8. 团队协作
9. 项目管理
10. 数据分析

请只返回以下JSON格式：
{{
    "专业技能": 分数,
    "证书要求": 分数,
    "创新能力": 分数,
    "学习能力": 分数,
    "抗压能力": 分数,
    "沟通能力": 分数,
    "实习能力": 分数,
    "团队协作": 分数,
    "项目管理": 分数,
    "数据分析": 分数
}}"""
    
    def _parse_response(self, ai_response):
        """解析AI返回的JSON"""
        ai_response = ai_response.strip()
        if ai_response.startswith('```json'):
            ai_response = ai_response[7:]
        if ai_response.startswith('```'):
            ai_response = ai_response[3:]
        if ai_response.endswith('```'):
            ai_response = ai_response[:-3]
        ai_response = ai_response.strip()
        
        scores = json.loads(ai_response)
        
        # 验证所有维度
        for key in DEFAULT_SCORES.keys():
            if key not in scores:
                scores[key] = 50
            else:
                scores[key] = max(0, min(100, int(scores[key])))
        
        return scores

# services/scoring_service.py
# 评分计算服务 - 综合竞争力算法

import math
from typing import List, Dict, Any


class ScoringService:
    """评分计算服务类"""
    
    # 维度权重（使用中文维度名）
    WEIGHTS = {
        '专业技能': 0.15,        # 专业技能权重
        '证书要求': 0.10,        # 证书权重
        '创新能力': 0.10,        # 创新能力权重
        '学习能力': 0.10,        # 学习能力权重
        '抗压能力': 0.10,        # 抗压能力权重
        '沟通能力': 0.10,        # 沟通能力权重
        '实习能力': 0.10,        # 实习能力权重
        '团队协作': 0.10,        # 团队协作权重
        '项目管理': 0.05,        # 项目管理权重
        '数据分析': 0.10         # 数据分析权重
    }
    
    @staticmethod
    def calculate_completeness(scores: Dict[str, int]) -> float:
        """
        计算画像完整度
        公式：非空且>0的维度数 / 总维度数
        """
        if not scores:
            return 0.0
        
        total_dimensions = len(scores)
        filled_dimensions = sum(1 for score in scores.values() if score > 0)
        completeness = filled_dimensions / total_dimensions if total_dimensions > 0 else 0.0
        
        return round(completeness, 2)
    
    @staticmethod
    def calculate_percentile(student_score: float, all_scores: List[float]) -> float:
        """
        计算分位数（排名百分比）
        
        例如：返回90表示学生超过了90%的数据
        """
        if not all_scores:
            return 50.0
        
        sorted_scores = sorted(all_scores)
        n = len(sorted_scores)
        
        # 计算低于学生分数的数据个数
        below_count = sum(1 for s in sorted_scores if s < student_score)
        # 计算等于学生分数的数据个数
        equal_count = sum(1 for s in sorted_scores if s == student_score)
        
        # 使用改进的分位数公式（考虑相等情况）
        percentile = (below_count + 0.5 * equal_count) / n * 100
        
        return round(percentile, 2)
    
    @staticmethod
    def calculate_competitiveness_percentile(
        student_scores: Dict[str, int], 
        all_jobs_scores: List[Dict[str, Any]]
    ) -> float:
        """
        基于分位数的竞争力算法（40%权重）
        
        不看绝对分数，看学生在市场中的排名位置
        """
        if not all_jobs_scores:
            return 50.0
        
        percentile_scores = {}
        
        for dim in ScoringService.WEIGHTS.keys():
            student_score = student_scores.get(dim, 50)
            
            # 获取该维度所有岗位的分数
            dim_scores = [job.get('scores', {}).get(dim, 50) 
                         for job in all_jobs_scores]
            
            # 计算分位数
            percentile = ScoringService.calculate_percentile(student_score, dim_scores)
            percentile_scores[dim] = percentile
        
        # 加权计算综合竞争力
        weighted_score = 0.0
        total_weight = sum(ScoringService.WEIGHTS.values())
        
        for dim, weight in ScoringService.WEIGHTS.items():
            weighted_score += percentile_scores[dim] * weight
        
        competitiveness = weighted_score / total_weight if total_weight > 0 else 50.0
        
        return round(competitiveness, 2)
    
    @staticmethod
    def calculate_job_match_score(
        student_scores: Dict[str, int], 
        job_scores: Dict[str, int]
    ) -> float:
        """
        计算学生与单个岗位的匹配度
        
        使用加权余弦相似度
        """
        # 计算加权余弦相似度
        dot_product = 0.0
        student_norm = 0.0
        job_norm = 0.0
        
        for dim, weight in ScoringService.WEIGHTS.items():
            s_score = student_scores.get(dim, 50) * weight
            j_score = job_scores.get(dim, 50) * weight
            
            dot_product += s_score * j_score
            student_norm += s_score ** 2
            job_norm += j_score ** 2
        
        if student_norm == 0 or job_norm == 0:
            return 0.0
        
        cosine_sim = dot_product / (math.sqrt(student_norm) * math.sqrt(job_norm))
        
        # 转换为0-100分
        match_score = (cosine_sim + 1) / 2 * 100
        
        return round(match_score, 2)
    
    @staticmethod
    def calculate_competitiveness_matching(
        student_scores: Dict[str, int], 
        all_jobs_scores: List[Dict[str, Any]], 
        top_n: int = 20
    ) -> float:
        """
        基于岗位匹配度的竞争力算法（40%权重）
        
        找出学生最匹配的top_n个岗位，计算平均匹配度
        """
        if not all_jobs_scores:
            return 50.0
        
        # 计算与所有岗位的匹配度
        match_scores = []
        for job in all_jobs_scores:
            job_scores = job.get('scores', {})
            match = ScoringService.calculate_job_match_score(student_scores, job_scores)
            match_scores.append(match)
        
        # 排序，取前top_n个
        match_scores.sort(reverse=True)
        top_matches = match_scores[:top_n]
        
        # 计算平均匹配度
        avg_match = sum(top_matches) / len(top_matches) if top_matches else 50.0
        
        # 考虑匹配岗位的数量（机会多少）
        # 如果匹配度>80的岗位很多，说明机会多
        good_matches = sum(1 for m in match_scores if m > 80)
        opportunity_bonus = min(good_matches / 100, 0.1)  # 最多加10分
        
        competitiveness = avg_match * (1 + opportunity_bonus)
        
        return round(min(competitiveness, 100), 2)
    
    @staticmethod
    def calculate_advantage_score(
        student_scores: Dict[str, int], 
        all_jobs_scores: List[Dict[str, Any]]
    ) -> float:
        """
        计算优势维度得分（20%权重）
        
        识别学生的TOP3优势维度，计算市场稀缺性
        """
        if not all_jobs_scores:
            return 50.0
        
        # 识别学生的TOP3优势维度
        student_advantages = sorted(
            student_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # 计算优势维度在市场中的稀缺性
        advantage_score = 0.0
        
        for dim, score in student_advantages:
            # 获取该维度所有岗位的分数
            dim_scores = [job.get('scores', {}).get(dim, 50) 
                         for job in all_jobs_scores]
            
            # 计算达到学生水平的岗位比例
            high_score_count = sum(1 for s in dim_scores if s >= score)
            scarcity = 1 - (high_score_count / len(dim_scores))  # 稀缺度
            
            advantage_score += scarcity * 100
        
        advantage_score /= 3  # 平均
        
        return round(advantage_score, 2)
    
    @staticmethod
    def calculate_competitiveness_comprehensive(
        student_scores: Dict[str, int], 
        all_jobs_scores: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        综合竞争力算法（推荐）
        
        结合：分位数排名(40%) + 岗位匹配(40%) + 优势维度(20%)
        
        返回详细结果，包含各维度分析
        """
        if not all_jobs_scores:
            return {
                'competitiveness': 50.0,
                'percentile_score': 50.0,
                'matching_score': 50.0,
                'advantage_score': 50.0,
                'advantages': [],
                'top_matching_jobs': []
            }
        
        # 1. 计算分位数排名得分 (40%权重)
        percentile_score = ScoringService.calculate_competitiveness_percentile(
            student_scores, all_jobs_scores
        )
        
        # 2. 计算岗位匹配得分 (40%权重)
        matching_score = ScoringService.calculate_competitiveness_matching(
            student_scores, all_jobs_scores, top_n=20
        )
        
        # 3. 计算优势维度得分 (20%权重)
        advantage_score = ScoringService.calculate_advantage_score(
            student_scores, all_jobs_scores
        )
        
        # 识别TOP3优势维度
        student_advantages = sorted(
            student_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # 计算最匹配的岗位
        job_matches = []
        for job in all_jobs_scores:
            job_scores = job.get('scores', {})
            match = ScoringService.calculate_job_match_score(student_scores, job_scores)
            job_matches.append({
                'job_title': job.get('job_title', ''),
                'company': job.get('company', ''),
                'match_score': match,
                'salary': job.get('salary', '面议')
            })
        
        # 排序取前5个
        job_matches.sort(key=lambda x: x['match_score'], reverse=True)
        top_matching_jobs = job_matches[:5]
        
        # 综合计算
        competitiveness = (
            percentile_score * 0.4 +
            matching_score * 0.4 +
            advantage_score * 0.2
        )
        
        return {
            'competitiveness': round(competitiveness, 2),
            'percentile_score': percentile_score,
            'matching_score': matching_score,
            'advantage_score': advantage_score,
            'advantages': [
                {'dimension': dim, 'score': score} 
                for dim, score in student_advantages
            ],
            'top_matching_jobs': top_matching_jobs
        }
    
    @staticmethod
    def calculate_competitiveness(
        student_scores: Dict[str, int], 
        market_averages: Dict[str, float] = None
    ) -> float:
        """
        兼容旧接口的简单竞争力计算
        
        如果没有提供市场数据，返回默认值
        """
        if market_averages is None:
            market_averages = {key: 65 for key in ScoringService.WEIGHTS.keys()}
        
        weighted_score = 0.0
        total_weight = sum(ScoringService.WEIGHTS.values())
        
        for dim, weight in ScoringService.WEIGHTS.items():
            student_score = student_scores.get(dim, 50)
            market_avg = market_averages.get(dim, 50)
            
            if market_avg > 0:
                relative_score = (student_score / market_avg) * 100
            else:
                relative_score = 50
            
            weighted_score += relative_score * weight
        
        if total_weight > 0:
            competitiveness = weighted_score / total_weight
        else:
            competitiveness = 50.0
        
        competitiveness = max(0.0, min(100.0, competitiveness))
        return round(competitiveness, 2)

# app/services/scoring_service.py
# 评分服务 - 完整度和竞争力计算

import json
import os
from typing import Dict, List, Any
from loguru import logger


class ScoringService:
    """评分服务类"""
    
    DIMENSIONS = [
        '专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
        '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析'
    ]
    
    @staticmethod
    def calculate_completeness(scores: Dict[str, int]) -> float:
        """
        计算画像完整度
        
        非空且大于0的维度数 / 总维度数
        
        Args:
            scores: 能力评分字典
            
        Returns:
            完整度 (0-1)
        """
        if not scores:
            return 0.0
        
        valid_count = sum(1 for score in scores.values() if score is not None and score > 0)
        total_count = len(ScoringService.DIMENSIONS)
        
        return round(valid_count / total_count, 2) if total_count > 0 else 0.0
    
    @staticmethod
    def calculate_competitiveness(
        student_scores: Dict[str, int],
        all_jobs_scores: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        计算市场竞争力（综合算法）
        
        结合：分位数排名(40%) + 岗位匹配度(40%) + 优势维度(20%)
        
        Args:
            student_scores: 学生评分
            all_jobs_scores: 所有岗位评分列表
            
        Returns:
            竞争力分析结果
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
        percentile_score = ScoringService._calculate_percentile(student_scores, all_jobs_scores)
        
        # 2. 计算岗位匹配得分 (40%权重)
        matching_result = ScoringService._calculate_matching(student_scores, all_jobs_scores)
        matching_score = matching_result['score']
        top_matching_jobs = matching_result['top_jobs']
        
        # 3. 计算优势维度得分 (20%权重)
        advantage_result = ScoringService._calculate_advantage(student_scores, all_jobs_scores)
        advantage_score = advantage_result['score']
        advantages = advantage_result['advantages']
        
        # 综合计算
        competitiveness = (
            percentile_score * 0.4 +
            matching_score * 0.4 +
            advantage_score * 0.2
        )
        
        return {
            'competitiveness': round(competitiveness, 2),
            'percentile_score': round(percentile_score, 2),
            'matching_score': round(matching_score, 2),
            'advantage_score': round(advantage_score, 2),
            'advantages': advantages,
            'top_matching_jobs': top_matching_jobs
        }
    
    @staticmethod
    def _calculate_percentile(
        student_scores: Dict[str, int],
        all_jobs_scores: List[Dict[str, Any]]
    ) -> float:
        """计算分位数排名得分"""
        student_avg = sum(student_scores.values()) / len(student_scores) if student_scores else 0
        
        job_avgs = []
        for job in all_jobs_scores:
            job_scores = job.get('scores', {})
            if job_scores:
                avg = sum(job_scores.values()) / len(job_scores)
                job_avgs.append(avg)
        
        if not job_avgs:
            return 50.0
        
        # 计算分位数
        job_avgs.sort()
        position = sum(1 for avg in job_avgs if student_avg >= avg)
        percentile = (position / len(job_avgs)) * 100
        
        return percentile
    
    @staticmethod
    def _calculate_matching(
        student_scores: Dict[str, int],
        all_jobs_scores: List[Dict[str, Any]],
        top_n: int = 5
    ) -> Dict[str, Any]:
        """计算岗位匹配得分"""
        matches = []
        
        for job in all_jobs_scores:
            job_scores = job.get('scores', {})
            if job_scores:
                match_score = ScoringService.calculate_job_match_score(student_scores, job_scores)
                matches.append({
                    'job_title': job.get('job_title', ''),
                    'company': job.get('company', ''),
                    'match_score': match_score
                })
        
        if not matches:
            return {'score': 50.0, 'top_jobs': []}
        
        # 排序取前N
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        top_matches = matches[:top_n]
        
        # 匹配得分 = 前N个匹配度的平均值
        avg_match = sum(m['match_score'] for m in top_matches) / len(top_matches)
        
        return {
            'score': avg_match,
            'top_jobs': top_matches
        }
    
    @staticmethod
    def _calculate_advantage(
        student_scores: Dict[str, int],
        all_jobs_scores: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """计算优势维度得分"""
        if not all_jobs_scores:
            return {'score': 50.0, 'advantages': []}
        
        # 计算每个维度的市场平均值
        market_avgs = {}
        for dim in ScoringService.DIMENSIONS:
            values = [job.get('scores', {}).get(dim, 50) for job in all_jobs_scores]
            market_avgs[dim] = sum(values) / len(values) if values else 50
        
        # 找出学生的优势维度（高于市场平均）
        advantages = []
        for dim in ScoringService.DIMENSIONS:
            student_score = student_scores.get(dim, 0)
            market_avg = market_avgs.get(dim, 50)
            if student_score > market_avg:
                advantages.append({
                    'dimension': dim,
                    'score': student_score,
                    'market_avg': round(market_avg, 2),
                    'advantage': round(student_score - market_avg, 2)
                })
        
        # 按优势程度排序
        advantages.sort(key=lambda x: x['advantage'], reverse=True)
        
        # 优势得分 = 优势维度的平均超出值
        if advantages:
            avg_advantage = sum(a['advantage'] for a in advantages) / len(advantages)
            advantage_score = 50 + avg_advantage  # 基础分50 + 平均优势
        else:
            advantage_score = 50.0
        
        return {
            'score': min(100, advantage_score),
            'advantages': advantages[:5]  # 前5个优势维度
        }
    
    @staticmethod
    def calculate_job_match_score(
        student_scores: Dict[str, int],
        job_scores: Dict[str, float]
    ) -> float:
        """
        计算学生与岗位的匹配度
        
        使用余弦相似度
        """
        if not student_scores or not job_scores:
            return 0.0
        
        # 获取共同维度
        common_dims = set(student_scores.keys()) & set(job_scores.keys())
        if not common_dims:
            return 0.0
        
        # 计算余弦相似度
        dot_product = sum(student_scores[d] * job_scores[d] for d in common_dims)
        student_norm = sum(student_scores[d] ** 2 for d in common_dims) ** 0.5
        job_norm = sum(job_scores[d] ** 2 for d in common_dims) ** 0.5
        
        if student_norm == 0 or job_norm == 0:
            return 0.0
        
        similarity = dot_product / (student_norm * job_norm)
        return round(similarity * 100, 2)


# 创建全局评分服务实例
scoring_service = ScoringService()

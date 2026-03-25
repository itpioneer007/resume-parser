# app/services/market_service.py
# 市场数据服务 - 读取岗位画像库和关联图谱

import json
import os
from typing import Dict, List, Any, Optional
from loguru import logger


class MarketService:
    """市场数据服务类"""
    
    DIMENSIONS = [
        '专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
        '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析'
    ]
    
    _cache_loaded = False
    _cached_jobs = None
    _cached_graph = None
    
    @staticmethod
    def _get_project_root() -> str:
        """获取项目根目录"""
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    @staticmethod
    def get_job_profiles(use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        获取岗位画像列表
        
        Args:
            use_cache: 是否使用缓存
            
        Returns:
            岗位列表
        """
        if use_cache and MarketService._cache_loaded and MarketService._cached_jobs is not None:
            return MarketService._cached_jobs
        
        job_profile_path = os.path.join(MarketService._get_project_root(), 'data', '岗位画像库.json')
        
        if not os.path.exists(job_profile_path):
            logger.warning(f"⚠️ 岗位画像库文件不存在: {job_profile_path}")
            return []
        
        try:
            logger.info(f"📖 正在读取岗位画像库...")
            with open(job_profile_path, 'r', encoding='utf-8') as f:
                job_profiles = json.load(f)
            
            logger.info(f"✅ 成功读取 {len(job_profiles)} 个岗位数据")
            
            # 转换为标准格式
            standardized_jobs = []
            for job in job_profiles:
                scores = job.get('skills_scores', {})
                standardized_scores = {}
                
                for dim in MarketService.DIMENSIONS:
                    if dim in scores:
                        standardized_scores[dim] = float(scores[dim])
                    else:
                        standardized_scores[dim] = 50.0
                
                standardized_jobs.append({
                    'job_id': job.get('job_id', ''),
                    'job_title': job.get('job_title', ''),
                    'company': job.get('company', ''),
                    'salary': job.get('salary', '面议'),
                    'description': job.get('description', ''),
                    'category': job.get('category', '其他'),
                    'scores': standardized_scores
                })
            
            # 更新缓存
            if use_cache:
                MarketService._cached_jobs = standardized_jobs
                MarketService._cache_loaded = True
                logger.info(f"✅ 数据已缓存，共 {len(standardized_jobs)} 个岗位")
            
            return standardized_jobs
            
        except Exception as e:
            logger.error(f"❌ 读取岗位画像库失败: {e}")
            return []
    
    @staticmethod
    def get_job_graph_data(use_cache: bool = True) -> Dict[str, Any]:
        """
        获取岗位关联图谱数据
        
        Args:
            use_cache: 是否使用缓存
            
        Returns:
            图谱数据
        """
        if use_cache and MarketService._cached_graph is not None:
            return MarketService._cached_graph
        
        graph_path = os.path.join(MarketService._get_project_root(), '岗位关联图谱.json')
        
        if not os.path.exists(graph_path):
            logger.warning(f"⚠️ 岗位关联图谱文件不存在: {graph_path}")
            return {'nodes': [], 'edges': [], 'categories': []}
        
        try:
            with open(graph_path, 'r', encoding='utf-8') as f:
                graph_data = json.load(f)
            
            if use_cache:
                MarketService._cached_graph = graph_data
            
            return graph_data
        except Exception as e:
            logger.error(f"❌ 读取岗位关联图谱失败: {e}")
            return {'nodes': [], 'edges': [], 'categories': []}
    
    @staticmethod
    def get_promotion_paths(job_title: str) -> List[Dict[str, Any]]:
        """
        获取晋升路径
        
        Args:
            job_title: 岗位名称
            
        Returns:
            晋升路径列表
        """
        graph_data = MarketService.get_job_graph_data()
        edges = graph_data.get('edges', [])
        
        promotion_paths = []
        for edge in edges:
            if edge.get('type') == '晋升' and edge.get('source_name') == job_title:
                promotion_paths.append({
                    'from': edge['source_name'],
                    'to': edge['target_name'],
                    'similarity': edge.get('similarity', 0.7),
                    'description': edge.get('description', '')
                })
        
        return promotion_paths
    
    @staticmethod
    def get_transition_paths(job_title: str) -> List[Dict[str, Any]]:
        """
        获取换岗路径
        
        Args:
            job_title: 岗位名称
            
        Returns:
            换岗路径列表
        """
        graph_data = MarketService.get_job_graph_data()
        edges = graph_data.get('edges', [])
        
        transition_paths = []
        for edge in edges:
            if edge.get('type') == '换岗' and edge.get('source_name') == job_title:
                transition_paths.append({
                    'from': edge['source_name'],
                    'to': edge['target_name'],
                    'similarity': edge.get('similarity', 0.7),
                    'description': edge.get('description', '')
                })
        
        return transition_paths
    
    @staticmethod
    def get_career_paths_for_student(student_scores: Dict[str, int]) -> Dict[str, Any]:
        """
        为学生推荐职业发展路径
        
        Args:
            student_scores: 学生评分
            
        Returns:
            职业路径推荐
        """
        from app.services.scoring_service import ScoringService
        
        all_jobs = MarketService.get_job_profiles()
        
        if not all_jobs:
            return {
                'current_level': '初级',
                'promotion_recommendations': [],
                'transition_recommendations': [],
                'alternative_jobs': []
            }
        
        # 计算匹配度
        job_matches = []
        for job in all_jobs:
            job_scores = job.get('scores', {})
            match_score = ScoringService.calculate_job_match_score(student_scores, job_scores)
            job_matches.append({
                'job': job,
                'match_score': match_score
            })
        
        job_matches.sort(key=lambda x: x['match_score'], reverse=True)
        
        if not job_matches:
            return {
                'current_level': '初级',
                'promotion_recommendations': [],
                'transition_recommendations': [],
                'alternative_jobs': []
            }
        
        best_match = job_matches[0]
        best_job = best_match['job']
        best_job_title = best_job.get('job_title', '')
        
        # 获取路径
        promotion_paths = MarketService.get_promotion_paths(best_job_title)
        transition_paths = MarketService.get_transition_paths(best_job_title)
        
        # 计算当前水平
        avg_score = sum(student_scores.values()) / len(student_scores) if student_scores else 50
        if avg_score >= 80:
            current_level = '高级'
        elif avg_score >= 60:
            current_level = '中级'
        else:
            current_level = '初级'
        
        return {
            'current_level': current_level,
            'best_matching_job': {
                'title': best_job_title,
                'company': best_job.get('company', ''),
                'salary': best_job.get('salary', '面议'),
                'match_score': round(best_match['match_score'], 2)
            },
            'promotion_recommendations': promotion_paths[:3],
            'transition_recommendations': transition_paths[:3],
            'alternative_jobs': [
                {
                    'title': jm['job'].get('job_title', ''),
                    'company': jm['job'].get('company', ''),
                    'match_score': round(jm['match_score'], 2)
                }
                for jm in job_matches[1:4]
            ]
        }


# 创建全局市场服务实例
market_service = MarketService()

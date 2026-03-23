# services/market_service.py
# 市场数据服务（整合队友的岗位画像数据）- 支持缓存和大数据量

import json
import os
import pandas as pd
from typing import List, Dict, Any, Optional


class MarketService:
    """市场数据服务类"""
    
    # 维度列表（使用中文维度名）
    DIMENSIONS = [
        '专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
        '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析'
    ]
    
    # 缓存数据
    _cached_jobs: Optional[List[Dict[str, Any]]] = None
    _cached_averages: Optional[Dict[str, float]] = None
    _cached_statistics: Optional[Dict[str, Any]] = None
    _cache_loaded: bool = False
    
    @staticmethod
    def _get_job_profile_path() -> str:
        """获取岗位画像文件路径"""
        return os.path.join(
            os.path.dirname(__file__), '..', '..', '岗位画像库.json'
        )
    
    @staticmethod
    def clear_cache():
        """清除缓存"""
        MarketService._cached_jobs = None
        MarketService._cached_averages = None
        MarketService._cached_statistics = None
        MarketService._cache_loaded = False
        print("✓ 市场数据缓存已清除")
    
    @staticmethod
    def get_job_profiles(use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        从岗位画像库JSON文件读取所有岗位数据
        支持缓存，避免重复读取文件
        
        参数：
            use_cache: 是否使用缓存，默认True
        
        返回：
            标准化的岗位列表
        """
        # 如果缓存可用且允许使用缓存
        if use_cache and MarketService._cache_loaded and MarketService._cached_jobs is not None:
            return MarketService._cached_jobs
        
        job_profile_path = MarketService._get_job_profile_path()
        
        if not os.path.exists(job_profile_path):
            print(f"⚠ 岗位画像库文件不存在: {job_profile_path}")
            return []
        
        try:
            print(f"📖 正在读取岗位画像库...")
            with open(job_profile_path, 'r', encoding='utf-8') as f:
                job_profiles = json.load(f)
            
            print(f"✓ 成功读取 {len(job_profiles)} 个岗位数据")
            
            # 转换为标准格式
            standardized_jobs = []
            for job in job_profiles:
                # 直接使用队友的百分制评分
                scores = job.get('skills_scores', {})
                standardized_scores = {}
                
                for dim in MarketService.DIMENSIONS:
                    if dim in scores:
                        # 队友已经是0-100的百分制，直接使用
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
                print(f"✓ 数据已缓存，共 {len(standardized_jobs)} 个岗位")
            
            return standardized_jobs
            
        except Exception as e:
            print(f"❌ 读取岗位画像库失败: {str(e)}")
            return []
    
    @staticmethod
    def get_jobs_by_category(category: str) -> List[Dict[str, Any]]:
        """
        按岗位类别筛选
        
        参数：
            category: 岗位类别，如'技术开发类'、'产品运营类'等
        
        返回：
            该类别下的所有岗位
        """
        all_jobs = MarketService.get_job_profiles()
        return [job for job in all_jobs if job.get('category') == category]
    
    @staticmethod
    def get_jobs_by_title_keyword(keyword: str) -> List[Dict[str, Any]]:
        """
        按岗位名称关键词搜索
        
        参数：
            keyword: 关键词，如'Java'、'产品'等
        
        返回：
            匹配的岗位列表
        """
        all_jobs = MarketService.get_job_profiles()
        keyword = keyword.lower()
        return [
            job for job in all_jobs 
            if keyword in job.get('job_title', '').lower()
        ]
    
    @staticmethod
    def get_market_averages(use_cache: bool = True) -> Dict[str, float]:
        """
        获取市场平均分
        优先从队友生成的岗位画像库读取，如果没有则返回默认值
        
        参数：
            use_cache: 是否使用缓存
        """
        # 检查缓存
        if use_cache and MarketService._cached_averages is not None:
            return MarketService._cached_averages
        
        jobs = MarketService.get_job_profiles(use_cache)
        
        if not jobs:
            # 返回默认值
            defaults = {
                '专业技能': 65.0, '证书要求': 60.0, '创新能力': 62.0,
                '学习能力': 70.0, '抗压能力': 65.0, '沟通能力': 68.0,
                '实习能力': 63.0, '团队协作': 70.0, '项目管理': 58.0,
                '数据分析': 65.0
            }
            if use_cache:
                MarketService._cached_averages = defaults
            return defaults
        
        # 计算每个维度的平均值
        totals = {dim: 0.0 for dim in MarketService.DIMENSIONS}
        
        for job in jobs:
            for dim in MarketService.DIMENSIONS:
                totals[dim] += job['scores'].get(dim, 50.0)
        
        averages = {
            dim: round(totals[dim] / len(jobs), 1) 
            for dim in MarketService.DIMENSIONS
        }
        
        if use_cache:
            MarketService._cached_averages = averages
        
        print(f"✓ 市场平均分计算完成（基于{len(jobs)}个岗位）")
        return averages
    
    @staticmethod
    def get_job_statistics(use_cache: bool = True) -> Dict[str, Any]:
        """
        获取岗位数据统计信息
        
        返回：
            包含总数、平均分、薪资分布、类别分布等的统计信息
        """
        # 检查缓存
        if use_cache and MarketService._cached_statistics is not None:
            return MarketService._cached_statistics
        
        jobs = MarketService.get_job_profiles(use_cache)
        
        if not jobs:
            return {
                'total_jobs': 0,
                'averages': MarketService.get_market_averages(use_cache),
                'salary_distribution': {},
                'category_distribution': {},
                'top_skills': []
            }
        
        # 计算各维度平均分
        totals = {dim: 0.0 for dim in MarketService.DIMENSIONS}
        for job in jobs:
            for dim in MarketService.DIMENSIONS:
                totals[dim] += job['scores'].get(dim, 50.0)
        
        averages = {
            dim: round(value / len(jobs), 1) 
            for dim, value in totals.items()
        }
        
        # 薪资分布统计
        salary_ranges = {}
        for job in jobs:
            salary = job.get('salary', '面议')
            salary_ranges[salary] = salary_ranges.get(salary, 0) + 1
        
        # 类别分布统计
        category_dist = {}
        for job in jobs:
            category = job.get('category', '其他')
            category_dist[category] = category_dist.get(category, 0) + 1
        
        statistics = {
            'total_jobs': len(jobs),
            'averages': averages,
            'salary_distribution': salary_ranges,
            'category_distribution': category_dist,
            'top_skills': []  # 可以后续扩展
        }
        
        if use_cache:
            MarketService._cached_statistics = statistics
        
        return statistics
    
    @staticmethod
    def get_all_scores_list() -> List[Dict[str, Any]]:
        """
        获取所有岗位的评分列表（用于竞争力计算）
        
        返回格式与评分服务兼容的列表
        """
        jobs = MarketService.get_job_profiles()
        return [
            {
                'job_id': job.get('job_id', ''),
                'job_title': job.get('job_title', ''),
                'company': job.get('company', ''),
                'scores': job.get('scores', {})
            }
            for job in jobs
        ]
    
    @staticmethod
    def process_excel(file_path: str, ai_service) -> Dict[str, Any]:
        """
        处理Excel文件（保留原有功能）
        
        参数：
            file_path: Excel文件路径
            ai_service: AI服务实例
        
        返回：
            解析结果
        """
        try:
            df = pd.read_excel(file_path)
            
            required_columns = ['岗位名称', '岗位要求']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"xlsx文件缺少必要的列: {', '.join(missing_columns)}")
            
            total_rows = len(df)
            parsed_data = []
            
            for index, row in df.iterrows():
                try:
                    job_title = str(row.get('岗位名称', '')).strip()
                    requirements = str(row.get('岗位要求', '')).strip()
                    company = str(row.get('公司', '')).strip() if '公司' in row else ''
                    location = str(row.get('地点', '')).strip() if '地点' in row else ''
                    
                    if not job_title or not requirements:
                        continue
                    
                    # 调用AI转换
                    scores = ai_service.convert_requirements(requirements)
                    
                    parsed_data.append({
                        'job_title': job_title,
                        'company': company,
                        'location': location,
                        'requirements': requirements,
                        'scores': scores
                    })
                    
                except Exception as e:
                    print(f"处理第 {index + 1} 条数据时出错: {str(e)}")
                    continue
            
            return {
                'total': total_rows,
                'parsed': len(parsed_data),
                'data': parsed_data
            }
            
        except Exception as e:
            raise e

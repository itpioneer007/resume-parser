# routes/career_path_routes.py
# 职业发展路径路由 - 整合队友的岗位画像数据

from flask import Blueprint, jsonify, request
from app.models.student_profile import StudentProfile
from app.services.market_service import MarketService
from app.utils.logger import logger

career_bp = Blueprint('career', __name__)


@career_bp.route('/api/career-path/<student_id>', methods=['GET'])
def get_career_path(student_id):
    """
    获取学生的职业发展路径推荐
    
    基于学生的能力画像，结合队友生成的岗位关联图谱，
    推荐最适合的晋升和换岗路径。
    
    参数：
        student_id: 学生学号
    
    返回：
        {
            "code": 200,
            "message": "获取成功",
            "data": {
                "current_level": "中级",
                "best_matching_job": {
                    "title": "Java开发工程师",
                    "company": "阿里巴巴",
                    "salary": "15-25K",
                    "match_score": 85.5
                },
                "promotion_recommendations": [
                    {
                        "from": "Java开发工程师",
                        "to": "高级Java开发",
                        "similarity": 0.85,
                        "description": "从Java开发工程师晋升到高级Java开发，需要积累相关经验"
                    }
                ],
                "transition_recommendations": [
                    {
                        "from": "Java开发工程师",
                        "to": "Python开发工程师",
                        "similarity": 0.75,
                        "description": "可从Java开发工程师换岗到Python开发工程师，技能相似度75%"
                    }
                ],
                "alternative_jobs": [...]
            }
        }
    """
    try:
        logger.info(f"【职业路径】查询学生 {student_id} 的职业发展路径")
        
        # 查询学生信息
        student = StudentProfile.query.filter_by(student_id=student_id).first()
        
        if not student:
            return jsonify({
                'code': 404,
                'message': '未找到该学生的画像信息'
            }), 404
        
        # 获取学生的能力评分
        score_fields = [
            '专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
            '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析'
        ]
        
        student_scores = {field: getattr(student, field, 50) for field in score_fields}
        
        # 获取职业发展路径推荐
        career_paths = MarketService.get_career_paths_for_student(student_scores)
        
        # 添加学生基本信息
        result = {
            'student_id': student_id,
            'name': student.name,
            'completeness': student.completeness,
            'competitiveness': student.competitiveness,
            'scores': student_scores,
            **career_paths
        }
        
        logger.info(f"【职业路径】成功生成 {student_id} 的发展路径推荐")
        
        return jsonify({
            'code': 200,
            'message': '获取成功',
            'data': result
        }), 200
        
    except Exception as e:
        logger.error(f"【职业路径】查询失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'获取失败: {str(e)}'
        }), 500


@career_bp.route('/api/job-graph', methods=['GET'])
def get_job_graph():
    """
    获取完整的岗位关联图谱数据
    
    用于前端可视化展示岗位之间的晋升和换岗关系
    
    返回：
        {
            "code": 200,
            "message": "获取成功",
            "data": {
                "nodes": [...],  // 岗位节点
                "edges": [...],  // 关联关系
                "categories": [...],  // 岗位分类
                "statistics": {
                    "total_jobs": 50,
                    "total_relations": 120,
                    "promotion_relations": 80,
                    "transition_relations": 40
                }
            }
        }
    """
    try:
        logger.info("【岗位图谱】获取岗位关联图谱数据")
        
        graph_data = MarketService.get_job_graph_data()
        
        return jsonify({
            'code': 200,
            'message': '获取成功',
            'data': graph_data
        }), 200
        
    except Exception as e:
        logger.error(f"【岗位图谱】获取失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'获取失败: {str(e)}'
        }), 500


@career_bp.route('/api/job-graph/simple', methods=['GET'])
def get_simple_job_graph():
    """
    获取简化版岗位关联图谱（适合前端可视化）
    
    返回：
        {
            "code": 200,
            "message": "获取成功",
            "data": {
                "nodes": [...],
                "edges": [...],
                "categories": [...]
            }
        }
    """
    try:
        logger.info("【岗位图谱】获取简化版图谱数据")
        
        # 读取简化版图谱
        import os
        import json
        
        simple_graph_path = os.path.join(
            os.path.dirname(__file__), '..', '..', '岗位关联图谱_简化版.json'
        )
        
        if not os.path.exists(simple_graph_path):
            return jsonify({
                'code': 404,
                'message': '简化版图谱文件不存在'
            }), 404
        
        with open(simple_graph_path, 'r', encoding='utf-8') as f:
            simple_graph = json.load(f)
        
        return jsonify({
            'code': 200,
            'message': '获取成功',
            'data': simple_graph
        }), 200
        
    except Exception as e:
        logger.error(f"【岗位图谱】获取失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'获取失败: {str(e)}'
        }), 500


@career_bp.route('/api/promotion-path/<job_title>', methods=['GET'])
def get_promotion_path_by_job(job_title):
    """
    获取指定岗位的晋升路径
    
    参数：
        job_title: 岗位名称（URL编码）
    
    返回：
        {
            "code": 200,
            "message": "获取成功",
            "data": {
                "job_title": "Java开发工程师",
                "promotion_paths": [...]
            }
        }
    """
    try:
        from urllib.parse import unquote
        
        # URL解码
        decoded_title = unquote(job_title)
        logger.info(f"【晋升路径】查询岗位 {decoded_title} 的晋升路径")
        
        promotion_paths = MarketService.get_promotion_paths(decoded_title)
        
        return jsonify({
            'code': 200,
            'message': '获取成功',
            'data': {
                'job_title': decoded_title,
                'promotion_paths': promotion_paths
            }
        }), 200
        
    except Exception as e:
        logger.error(f"【晋升路径】获取失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'获取失败: {str(e)}'
        }), 500


@career_bp.route('/api/transition-path/<job_title>', methods=['GET'])
def get_transition_path_by_job(job_title):
    """
    获取指定岗位的换岗路径
    
    参数：
        job_title: 岗位名称（URL编码）
    
    返回：
        {
            "code": 200,
            "message": "获取成功",
            "data": {
                "job_title": "Java开发工程师",
                "transition_paths": [...]
            }
        }
    """
    try:
        from urllib.parse import unquote
        
        # URL解码
        decoded_title = unquote(job_title)
        logger.info(f"【换岗路径】查询岗位 {decoded_title} 的换岗路径")
        
        transition_paths = MarketService.get_transition_paths(decoded_title)
        
        return jsonify({
            'code': 200,
            'message': '获取成功',
            'data': {
                'job_title': decoded_title,
                'transition_paths': transition_paths
            }
        }), 200
        
    except Exception as e:
        logger.error(f"【换岗路径】获取失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'获取失败: {str(e)}'
        }), 500

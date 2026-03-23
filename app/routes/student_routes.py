# routes/student_routes.py
# 学生画像路由

from flask import Blueprint, jsonify, request
from app.models.student_profile import db, StudentProfile
from app.services.scoring_service import ScoringService
from app.services.ai_service import AIService, DEFAULT_SCORES
from app.services.market_service import MarketService
from config.config import config
from app.utils.logger import logger
student_bp = Blueprint('student', __name__, url_prefix='/api')


@student_bp.route('/student/<student_id>', methods=['GET'])
def get_student(student_id):
    """查询单个学生画像"""
    logger.info(f"【查询学生】学号: {student_id}")  # ← 记录请求
    
    try:
        student = StudentProfile.query.filter_by(student_id=student_id).first()
        
        if not student:
            logger.warning(f"【查询失败】学生不存在: {student_id}")  # ← 记录警告
            return jsonify({
                'code': 404,
                'message': '未找到该学生的画像信息'
            }), 404
        
        logger.info(f"【查询成功】学号: {student_id}, 姓名: {student.name}")  # ← 记录成功
        return jsonify({
            'code': 200,
            'message': '查询成功',
            'data': student.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"【查询异常】学号: {student_id}, 错误: {str(e)}", exc_info=True)  # ← 记录错误
        return jsonify({
            'code': 500,
            'message': f'查询失败: {str(e)}'
        }), 500


@student_bp.route('/students', methods=['GET'])
def get_all_students():
    """查询所有学生画像（分页）"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        pagination = StudentProfile.query.order_by(
            StudentProfile.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'code': 200,
            'message': '查询成功',
            'data': {
                'students': [student.to_dict() for student in pagination.items],
                'total': pagination.total,
                'pages': pagination.pages,
                'current_page': page
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'查询失败: {str(e)}'
        }), 500


@student_bp.route('/student/manual', methods=['POST'])
def create_student_manual():
    """
    手动创建学生画像
    用户填写简历内容，AI自动解析为10维度评分
    支持换行符，简历内容会保存为txt文件
    """
    import os
    import time
    
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data or 'student_id' not in data or 'name' not in data:
            return jsonify({
                'code': 400,
                'message': '缺少必填字段：student_id 和 name'
            }), 400
        
        student_id = data.get('student_id', '').strip()
        name = data.get('name', '').strip()
        resume_content = data.get('resume_content', '')
        
        logger.info(f"【创建学生】学号: {student_id}, 姓名: {name}")
        
        if not student_id or not name:
            return jsonify({
                'code': 400,
                'message': 'student_id 和 name 不能为空'
            }), 400
        
        # 检查学号是否已存在
        existing = StudentProfile.query.filter_by(student_id=student_id).first()
        if existing:
            return jsonify({
                'code': 400,
                'message': f'学号 {student_id} 已存在'
            }), 400
        
        # 处理简历内容（支持字符串和数组两种格式）
        if resume_content:
            # 判断输入类型，统一转换为字符串
            if isinstance(resume_content, list):
                # 数组格式：用换行符连接
                resume_content = '\n'.join([str(item).strip() for item in resume_content if item])
                logger.info("【简历格式】数组格式，已转换为字符串")
            elif isinstance(resume_content, str):
                # 字符串格式：直接使用
                pass
            else:
                # 其他类型：转为字符串
                resume_content = str(resume_content)
            
            # 将换行符统一处理（兼容不同操作系统的换行符）
            resume_content = resume_content.replace('\r\n', '\n').replace('\r', '\n')
            resume_content = resume_content.strip()
            
            # 保存简历内容为txt文件
            upload_folder = 'uploads'
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)
            
            timestamp = int(time.time())
            txt_filename = f"{student_id}_{timestamp}.txt"
            txt_file_path = os.path.join(upload_folder, txt_filename)
            
            with open(txt_file_path, 'w', encoding='utf-8') as f:
                f.write(resume_content)
            
            file_size = os.path.getsize(txt_file_path)
            text_length = len(resume_content)
            
            logger.info(f"【保存简历】文件: {txt_filename}, 大小: {file_size} bytes")
            
            # 调用AI解析简历内容
            api_key = config['default'].OPENAI_API_KEY
            ai_service = AIService(api_key)
            scores = ai_service.parse_resume(resume_content)
            
            text_extracted = True
            file_path = txt_file_path
            original_filename = txt_filename
        else:
            # 没有简历内容，使用默认评分
            scores = DEFAULT_SCORES.copy()
            text_extracted = False
            text_length = 0
            file_path = ''
            original_filename = '手动填写'
            file_size = 0
        
        # 计算完整度和竞争力
        completeness = ScoringService.calculate_completeness(scores)
        
        # 使用综合竞争力算法
        all_jobs = MarketService.get_all_scores_list()
        competitiveness_result = ScoringService.calculate_competitiveness_comprehensive(
            scores, all_jobs
        )
        competitiveness = competitiveness_result['competitiveness']
        
        # 创建记录
        student = StudentProfile(
            student_id=student_id,
            name=name,
            file_path=file_path,
            original_filename=original_filename,
            file_size=file_size,
            text_extracted=text_extracted,
            text_length=text_length,
            completeness=completeness,
            competitiveness=competitiveness,
            **scores
        )
        
        db.session.add(student)
        db.session.commit()
        
        logger.info(f"【创建成功】学号: {student_id}, 完整度: {completeness}, 竞争力: {competitiveness}")
        
        return jsonify({
            'code': 200,
            'message': '创建成功',
            'data': {
                'student': student.to_dict(),
                'parsed_from_ai': text_extracted,
                'resume_saved': bool(resume_content)
            }
        }), 200
        
    except Exception as e:
        logger.error(f"【创建失败】错误: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'创建失败: {str(e)}'
        }), 500

@student_bp.route('/student/<student_id>', methods=['PUT'])
def update_student(student_id):
    """更新学生画像"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'code': 400,
                'message': '请求数据不能为空'
            }), 400
        
        student = StudentProfile.query.filter_by(student_id=student_id).first()
        
        if not student:
            return jsonify({
                'code': 404,
                'message': '未找到该学生的画像信息'
            }), 404
        
        # 更新姓名
        if 'name' in data:
            student.name = data['name'].strip()
        
        # 更新评分（使用中文维度名）
        score_fields = [
            '专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
            '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析'
        ]
        
        scores_updated = False
        for field in score_fields:
            if field in data:
                value = int(data[field])
                if not (0 <= value <= 100):
                    return jsonify({
                        'code': 400,
                        'message': f'{field} 必须在0-100之间'
                    }), 400
                setattr(student, field, value)
                scores_updated = True
        
        # 重新计算完整度和竞争力
        if scores_updated:
            scores = {field: getattr(student, field) for field in score_fields}
            student.completeness = ScoringService.calculate_completeness(scores)
            
            # 使用综合竞争力算法
            all_jobs = MarketService.get_all_scores_list()
            competitiveness_result = ScoringService.calculate_competitiveness_comprehensive(
                scores, all_jobs
            )
            student.competitiveness = competitiveness_result['competitiveness']
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '更新成功',
            'data': student.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'更新失败: {str(e)}'
        }), 500


@student_bp.route('/student/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    """删除学生画像"""
    try:
        import os
        
        student = StudentProfile.query.filter_by(student_id=student_id).first()
        
        if not student:
            return jsonify({
                'code': 404,
                'message': '未找到该学生的画像信息'
            }), 404
        
        # 删除关联文件
        if student.file_path and os.path.exists(student.file_path):
            try:
                os.remove(student.file_path)
            except Exception as e:
                print(f"删除文件时出错: {str(e)}")
        
        db.session.delete(student)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '删除成功'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}'
        }), 500
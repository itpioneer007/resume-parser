# routes/upload_routes.py
# 文件上传路由

import os
import time
from flask import Blueprint, jsonify, request, current_app
from werkzeug.utils import secure_filename
from app.models.student_profile import db, StudentProfile
from app.services.file_service import FileService
from app.services.ai_service import AIService, DEFAULT_SCORES
from app.services.scoring_service import ScoringService
from app.services.market_service import MarketService
from config.config import config
from app.utils.logger import logger
#专门用来文件上传，只要有文件上传到这个入口（'/'），下面代码就知道要干活了
upload_bp = Blueprint('upload', __name__)
@upload_bp.route('/', methods=['GET'])
def index():
    """首页接口"""
    
    return jsonify({
        'code': 200,
        'message': '欢迎使用学生简历解析系统',
        'data': {
            'version': '1.0.0',
            'endpoints': {
                'upload': '/upload',
                'students': '/api/students',
                'market_data': '/api/market-data'
            }
        }
    }), 200
    #你该去哪个路径查询你想要的内容
    # 例如：/upload
    # 例如：/api/students
    # 例如：/api/market-data



@upload_bp.route('/upload', methods=['POST'])
def upload_file():
    """文件上传接口"""
    logger.info("【文件上传】收到上传请求")  # ← 记录请求
    
    try:
        # 验证必填字段
        if 'resume' not in request.files:
            logger.warning("【上传失败】缺少文件字段")  # ← 记录警告
            return jsonify({
                'code': 400,
                'message': '缺少文件字段，请确保表单中包含 resume 字段'
            }), 400
        
        #在表格里获取（get）学号和名字，没有填这个内容的话，就默认是空值
        #并且去掉空格，防止多空格就以为是不同的学号或姓名

        file = request.files['resume']
        student_id = request.form.get('student_id', '').strip()
        name = request.form.get('name', '').strip()
       
        logger.info(f"【文件上传】学号: {student_id}, 姓名: {name}, 文件名: {file.filename}")  # ← 记录详细信息

        if file.filename == '':
            return jsonify({
                'code': 400,
                'message': '未选择文件'
            }), 400
        
        # 验证文件类型，只允许上传PDF、Word、TXT、图片文件
        if not FileService.allowed_file(file.filename):
            return jsonify({
                'code': 400,
                'message': '不支持的文件类型，请上传 PDF、Word、TXT 或图片文件'
            }), 400
        
        # 获取表单数据
        student_id = request.form.get('student_id', '').strip()
        name = request.form.get('name', '').strip()
        
        if not student_id and not name:
            return jsonify({
                'code':400,
                'message':'缺少字段student_id 和 name'
            })

        elif not student_id :
            return jsonify({
                'code' : 400,
                'message': '缺少必填字段：student_id'
            }),400

        elif not name:
            return jsonify({
                'code':400,
                'message':'缺少必填字段：name'
            })
        #student_id 和 name 都不能为空
        
        #询问上传文件夹在哪里(UPLOAD_FOLDER--> 去配置文件里查可能会写 文件夹路径)，默认为/uploads（不管有没有）
        #然后将文件夹地址传给upload_folder
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')

         #检查能不能找到上述upload_folder所指的位置,如果到了那个位置没有，就创建一个
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
       
        #产生一个合法的文件名，防止被恶意文件名攻击
        #再明确(简历)文件路径在哪里，路径为/uploads/安全文件名
        #将文件保存到uploads文件夹里
        
        safe_filename = FileService.generate_filename(student_id, file.filename)
        file_path = os.path.join(upload_folder, safe_filename)
        file.save(file_path)
        
        

         #调用方法提取文件里的文本内容
        resume_text = FileService.extract_text(file_path)
    
        # 先用api密钥解锁ai服务
        api_key = config['default'].OPENAI_API_KEY

        #然后准备调用ai解析服务
        ai_service = AIService(api_key)

        #最后解析简历文本（获取学生能力画像）
        #如果简历文本为空，就用默认的分数
        scores = ai_service.parse_resume(resume_text) if resume_text else DEFAULT_SCORES.copy()
        
        # 计算完整度
        completeness = ScoringService.calculate_completeness(scores)

        # 获取所有岗位数据用于综合竞争力计算
        all_jobs = MarketService.get_all_scores_list()
        
        # 使用综合竞争力算法（基于一万条岗位数据）
        # 包含：分位数排名(40%) + 岗位匹配度(40%) + 优势维度(20%)
        competitiveness_result = ScoringService.calculate_competitiveness_comprehensive(
            scores, all_jobs
        )
        
        competitiveness = competitiveness_result['competitiveness']
        
        # 先从数据库查询（query），由于有多个不同的数据，所以过滤（filter_by）依靠查找student_id相同的记录（学号是唯一的），拿第一条就可以了
        existing_student = StudentProfile.query.filter_by(student_id=student_id).first()
        #student_id = student_id 就是把右边的值赋值给左边数据库字段含有的student_id对象

        if existing_student:
            #发现在数据库里面找到了同样的文件（旧文件），现在又上传了一个一模一样的文件（新文件）
            if existing_student.file_path and os.path.exists(existing_student.file_path):
                try:
                    #删除数据库的学生旧文件
                    os.remove(existing_student.file_path)
                    #告诉系统那个旧文件在哪里，然后通过路径找到它，然后把它删了
                except Exception as e:
                    #防止删除旧文件时出现意外错误（比如：文件被占用了）
                    print(f"删除旧文件时出错: {str(e)}")
            
            # 更新记录（把右边的值赋值给左边的数据库字段）
            #把数据库原有的学生简历进行更新
            existing_student.name = name
            existing_student.file_path = file_path
            existing_student.original_filename = file.filename
            existing_student.file_size = os.path.getsize(file_path)

            #只要提取到了文本，其长度就一定大于零，反之。
            #它（text_extracted）的数据类型是布尔类型
            existing_student.text_extracted = len(resume_text) > 0

            existing_student.text_length = len(resume_text)
            existing_student.completeness = completeness
            existing_student.competitiveness = competitiveness

            #等价于existing_student.key = value
            #其中scores表示的是一个字典<{'key': 'value'}类型>
            #依次遍历key和对应的value,如：key = skill_score , value = 90;existing_student.skill_score = 90
            for key, value in scores.items():
                setattr(existing_student, key, value)

            #把修改的数据真正的提交给数据库
            db.session.commit()

            #给变量is_update赋值为True，表示已更新数据
            is_update = True


            student = existing_student
        else:
            #创建新记录
            #就像你去办证，工作人员拿一张新表格（StudentProfile(...)），
            #填完后把这张表格放在你面前（student = ...），后面盖章、归档、给你回执都用这张表格。
            student = StudentProfile(
                student_id=student_id,
                name=name,
                file_path=file_path,
                original_filename=file.filename,

                #文件大小
                file_size=os.path.getsize(file_path),

                text_extracted=len(resume_text) > 0,
                text_length=len(resume_text),
                completeness=completeness,

                competitiveness=competitiveness,
                #能力画像
                #**scores 就像 自动分拣机，不管快递箱里有多少东西，都能自动摆到对应的货架上。
                **scores
            )
            #分流处理——如果学生存在就更新，不存在就新建，然后统一存到 student 变量里，方便最后返回结果。
            db.session.add(student)
            db.session.commit()
            is_update = False
        
        logger.info(f"【上传成功】学号: {student_id}, 文件大小: {os.path.getsize(file_path)} bytes")  # ← 记录成功

        return jsonify({
            'code': 200,
            'message': '上传成功',
            'data': {
                'file_path': file_path,
                'filename': safe_filename,
                'original_filename': file.filename,
                'student_id': student_id,
                'name': name,
                'file_size': os.path.getsize(file_path),
                'text_extracted': len(resume_text) > 0,
                'text_length': len(resume_text),
                'scores': scores,
                'completeness': completeness,
                'competitiveness': competitiveness,
                'competitiveness_analysis': {
                    'percentile_score': competitiveness_result.get('percentile_score'),
                    'matching_score': competitiveness_result.get('matching_score'),
                    'advantage_score': competitiveness_result.get('advantage_score'),
                    'advantages': competitiveness_result.get('advantages', []),
                    'top_matching_jobs': competitiveness_result.get('top_matching_jobs', [])
                },
                'career_path_url': f'/api/career-path/{student_id}',  # 职业发展路径查询链接
                'is_update': is_update
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'服务器内部错误: {str(e)}'
        }), 500
        
@upload_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    logger.debug("【健康检查】服务正常")  # ← debug级别，开发时用
    return jsonify({
        'code': 200,
        'message': '服务正常运行',
        'data': {
            'status': 'healthy',
            'timestamp': time.time()
        }
    }), 200
# routes/market_routes.py
# 市场数据路由（简化版 - 移除JobRequirement依赖）

import os
import tempfile
from flask import Blueprint, jsonify, request
from app.services.ai_service import AIService
from app.services.market_service import MarketService
from config.config import config

market_bp = Blueprint('market', __name__, url_prefix='/api')


@market_bp.route('/market-data/upload', methods=['POST'])
def upload_market_data():
    """上传市场岗位数据（简化版 - 仅解析不保存）"""
    try:
        if 'file' not in request.files:
            return jsonify({
                'code': 400,
                'message': '缺少文件字段'
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'code': 400,
                'message': '未选择文件'
            }), 400
        
        if not file.filename.endswith('.xlsx'):
            return jsonify({
                'code': 400,
                'message': '请上传xlsx文件'
            }), 400
        
        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            file.save(tmp_file.name)
            tmp_file_path = tmp_file.name
        
        try:
            # 处理Excel文件
            api_key = config['default'].OPENAI_API_KEY
            ai_service = AIService(api_key)
            result = MarketService.process_excel(tmp_file_path, ai_service)
            
            os.remove(tmp_file_path)
            
            return jsonify({
                'code': 200,
                'message': '市场数据解析成功（未保存到数据库）',
                'data': result
            }), 200
            
        except Exception as e:
            if os.path.exists(tmp_file_path):
                os.remove(tmp_file_path)
            raise e
            
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'处理市场数据时出错: {str(e)}'
        }), 500


@market_bp.route('/market-data', methods=['GET'])
def get_market_data():
    """获取市场数据（简化版 - 返回默认数据）"""
    try:
        # 返回默认市场数据
        market_averages = MarketService.get_market_averages()
        
        return jsonify({
            'code': 200,
            'message': '查询成功（返回默认数据）',
            'data': {
                'averages': market_averages,
                'note': '此版本返回默认市场数据，后续可由其他模块提供真实数据'
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'查询失败: {str(e)}'
        }), 500


@market_bp.route('/market-data/statistics', methods=['GET'])
def get_market_statistics():
    """获取市场数据统计（简化版）"""
    try:
        market_averages = MarketService.get_market_averages()
        
        return jsonify({
            'code': 200,
            'message': '查询成功（返回默认数据）',
            'data': {
                'total_jobs': 0,
                'averages': market_averages,
                'job_title_distribution': [],
                'note': '此版本返回默认统计数据，后续可由其他模块提供真实数据'
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'查询失败: {str(e)}'
        }), 500
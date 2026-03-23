# init_db.py
# 数据库初始化脚本
# 使用SQLAlchemy自动创建表

import os
from app import create_app, db
from app.models.student_profile import StudentProfile

def init_database():
    """
    初始化数据库
    创建所有表，包含完整度和竞争力字段
    """
    app = create_app()
    
    with app.app_context():
        try:
            # 检查表是否存在
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            
            # 获取现有表
            existing_tables = inspector.get_table_names()
            
            if 'student_profile' in existing_tables:
                # 表已存在，检查是否缺少字段
                columns = [col['name'] for col in inspector.get_columns('student_profile')]
                
                # 检查中文维度名字段
                required_fields = ['专业技能', '证书要求', '创新能力', '学习能力', '抗压能力',
                                 '沟通能力', '实习能力', '团队协作', '项目管理', '数据分析',
                                 'completeness', 'competitiveness']
                
                missing_fields = [field for field in required_fields if field not in columns]
                
                if missing_fields:
                    print(f"警告: student_profile表已存在，但缺少字段: {', '.join(missing_fields)}")
                    print("建议: 删除旧的数据库文件后重新创建")
                    print("或者: 手动执行SQL添加缺失的字段")
                    print("\nSQL语句:")
                    for field in missing_fields:
                        if field in ['completeness', 'competitiveness']:
                            print(f"ALTER TABLE student_profile ADD COLUMN {field} FLOAT DEFAULT 0.0;")
                        else:
                            print(f"ALTER TABLE student_profile ADD COLUMN \"{field}\" INTEGER DEFAULT 50;")
                else:
                    print("✓ student_profile表已存在且包含所有字段")
                    print(f"  - 包含10个中文维度字段")
                    print(f"  - 包含完整度和竞争力字段")
            else:
                # 表不存在，创建所有表
                db.create_all()
                print("✓ 数据库表创建成功！")
                print("\n已创建的表：")
                print("  - student_profile (学生画像表)")
                print("\n包含的字段：")
                print("  - 基本信息: id, student_id, name")
                print("  - 文件信息: file_path, original_filename, file_size")
                print("  - 文本信息: text_extracted, text_length")
                print("  - 10个维度评分（中文）:")
                print("    · 专业技能")
                print("    · 证书要求")
                print("    · 创新能力")
                print("    · 学习能力")
                print("    · 抗压能力")
                print("    · 沟通能力")
                print("    · 实习能力")
                print("    · 团队协作")
                print("    · 项目管理")
                print("    · 数据分析")
                print("  - 分析结果: completeness, competitiveness")
                print("  - 时间戳: created_at, updated_at")
                
        except Exception as e:
            print(f"创建表时出错: {str(e)}")
            print("\n请确保：")
            print("1. 已安装所有依赖: pip install -r requirements.txt")
            print("2. 配置文件正确")

if __name__ == '__main__':
    init_database()

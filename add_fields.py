from app import create_app, db

def add_missing_fields():
    """
    添加缺失的数据库字段
    """
    app = create_app()
    
    with app.app_context():
        try:
            # 添加 completeness 字段
            with db.engine.connect() as conn:
                conn.execute(db.text("ALTER TABLE student_profile ADD COLUMN completeness FLOAT DEFAULT 0.0"))
            print("✓ 成功添加 completeness 字段")
        except Exception as e:
            print(f"✗ 添加 completeness 字段时出错: {e}")
        
        try:
            # 添加 competitiveness 字段
            with db.engine.connect() as conn:
                conn.execute(db.text("ALTER TABLE student_profile ADD COLUMN competitiveness FLOAT DEFAULT 0.0"))
            print("✓ 成功添加 competitiveness 字段")
        except Exception as e:
            print(f"✗ 添加 competitiveness 字段时出错: {e}")
        
        print("\n字段添加完成！")

if __name__ == '__main__':
    add_missing_fields()
# app/services/file_service.py
# 文件处理服务 - 文本提取

import os
import time
from pathlib import Path
from typing import Tuple, Optional
from loguru import logger
from config.settings import settings


class FileService:
    """文件处理服务"""
    
    @staticmethod
    def validate_file(filename: str, file_size: int) -> Tuple[bool, str]:
        """
        验证文件
        
        Args:
            filename: 文件名
            file_size: 文件大小
            
        Returns:
            (是否有效, 错误信息)
        """
        # 检查文件扩展名
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        if ext not in settings.ALLOWED_EXTENSIONS:
            return False, f"不支持的文件格式: {ext}"
        
        # 检查文件大小
        if file_size > settings.MAX_FILE_SIZE:
            max_mb = settings.MAX_FILE_SIZE / (1024 * 1024)
            return False, f"文件大小超过限制: {max_mb}MB"
        
        return True, ""
    
    @staticmethod
    def generate_filename(student_id: str, original_filename: str) -> str:
        """
        生成安全的文件名
        
        Args:
            student_id: 学号
            original_filename: 原始文件名
            
        Returns:
            新文件名
        """
        timestamp = int(time.time())
        ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'txt'
        return f"{student_id}_{timestamp}.{ext}"
    
    @staticmethod
    async def save_file(file_content: bytes, filename: str) -> str:
        """
        保存文件
        
        Args:
            file_content: 文件内容
            filename: 文件名
            
        Returns:
            文件路径
        """
        # 确保上传目录存在
        upload_dir = Path(settings.UPLOAD_FOLDER)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存文件
        file_path = upload_dir / filename
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return str(file_path)
    
    @staticmethod
    async def extract_text(file_path: str) -> str:
        """
        从文件中提取文本
        
        Args:
            file_path: 文件路径
            
        Returns:
            提取的文本
        """
        ext = file_path.rsplit('.', 1)[1].lower() if '.' in file_path else ''
        
        try:
            if ext == 'pdf':
                return await FileService._extract_from_pdf(file_path)
            elif ext == 'docx':
                return await FileService._extract_from_docx(file_path)
            elif ext == 'txt':
                return await FileService._extract_from_txt(file_path)
            elif ext in ['png', 'jpg', 'jpeg']:
                return await FileService._extract_from_image(file_path)
            else:
                return ""
        except Exception as e:
            logger.error(f"提取文本失败: {e}")
            return ""
    
    @staticmethod
    async def _extract_from_pdf(file_path: str) -> str:
        """从 PDF 提取文本"""
        import pdfplumber
        
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    
    @staticmethod
    async def _extract_from_docx(file_path: str) -> str:
        """从 Word 提取文本"""
        from docx import Document
        
        doc = Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    
    @staticmethod
    async def _extract_from_txt(file_path: str) -> str:
        """从 TXT 提取文本"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read().strip()
    
    @staticmethod
    async def _extract_from_image(file_path: str) -> str:
        """从图片提取文本（OCR）"""
        try:
            from PIL import Image
            import pytesseract
            
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            return text.strip()
        except Exception as e:
            logger.error(f"OCR 识别失败: {e}")
            return ""


# 创建全局文件服务实例
file_service = FileService()

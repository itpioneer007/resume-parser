# services/file_service.py
# 文件处理服务

import os
import pdfplumber
from docx import Document
from werkzeug.utils import secure_filename
import time
# 尝试导入OCR库
try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


class FileService:
    """文件处理服务类"""
    
    # 支持的文件扩展名
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx', 'jpg', 'jpeg', 'png', 'bmp'}
    
    @staticmethod
    def allowed_file(filename):
        """检查文件类型是否允许"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in FileService.ALLOWED_EXTENSIONS
    
    @staticmethod
    def generate_filename(student_id, original_filename):
        """生成安全的文件名"""
        timestamp = int(time.time())
        file_ext = original_filename.rsplit('.', 1)[1].lower()
        return f"{student_id}_{timestamp}.{file_ext}"
    
    @staticmethod
    def extract_text(file_path):
        """
        根据文件类型提取文本内容
        
        支持格式:
            - .txt: 直接读取文本内容
            - .pdf: 使用pdfplumber库提取文本
            - .docx: 使用python-docx库提取文本
            - .jpg/.jpeg/.png/.bmp: 使用OCR提取文本
        """
        file_ext = file_path.rsplit('.', 1)[1].lower()
        
        try:
            if file_ext == 'txt':
                return FileService._extract_from_txt(file_path)
            elif file_ext == 'pdf':
                return FileService._extract_from_pdf(file_path)
            elif file_ext == 'docx':
                return FileService._extract_from_docx(file_path)
            elif file_ext in ['jpg', 'jpeg', 'png', 'bmp']:
                return FileService._extract_from_image(file_path)
            else:
                print(f"不支持的文件类型: {file_ext}")
                return ""
                
        except Exception as e:
            print(f"提取文本时出错: {str(e)}")
            return ""
    
    @staticmethod
    def _extract_from_txt(file_path):
        """从txt文件提取文本"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
    
    @staticmethod
    def _extract_from_pdf(file_path):
        """从PDF文件提取文本"""
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    
    @staticmethod
    def _extract_from_docx(file_path):
        """从Word文件提取文本"""
        doc = Document(file_path)
        text = []
        for para in doc.paragraphs:
            if para.text.strip():
                text.append(para.text)
        return "\n".join(text)
    
    @staticmethod
    def _extract_from_image(file_path):
        """从图片文件提取文本（OCR）"""
        if not OCR_AVAILABLE:
            print("OCR库未安装，无法解析图片文件")
            return ""
        
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            return text.strip()
        except Exception as e:
            print(f"OCR识别图片时出错: {str(e)}")
            return ""
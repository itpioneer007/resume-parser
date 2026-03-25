#test_ocr.py
#测试OCR接口

import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

img = Image.open("测试文件.jpg")
text = pytesseract.image_to_string(img,lang = "chi_sim + eng")
print(f"OCR识别到的文件长度为:{len(text)}")
print(f"text的前五十个字符为{text[:50]}")
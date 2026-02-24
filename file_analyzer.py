import os
import json
from docx import Document
from docx.shared import Inches
import pandas as pd
import fitz  # PyMuPDF
from PIL import Image
import io
import base64
import ollama


class FileAnalyzer:
    def __init__(self, models=['llama3.2', 'gemma2:2b', 'mistral:7b']):
        """
        初始化文件分析器
        :param models: 用于分析的Ollama模型列表
        """
        self.models = models
        
    def encode_image(self, image_path):
        """将图像编码为base64字符串"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_image_with_model(self, image_path, model):
        """使用指定模型分析图像"""
        base64_image = self.encode_image(image_path)
        
        prompt = "请详细描述这张图片的内容，包括主要对象、颜色、场景等信息。"
        
        try:
            response = ollama.chat(
                model=model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt,
                        'images': [base64_image]
                    }
                ]
            )
            return response['message']['content']
        except Exception as e:
            return f"使用模型 {model} 分析图像时出错: {str(e)}"
    
    def analyze_pdf_with_model(self, pdf_path, model):
        """使用指定模型分析PDF文档"""
        try:
            doc = fitz.open(pdf_path)
            text_content = ""
            
            # 提取文本内容
            for page_num in range(min(5, len(doc))):  # 只处理前5页避免过大文件
                page = doc.load_page(page_num)
                text_content += page.get_text()
                
            if len(text_content) > 4000:  # 截断过长文本
                text_content = text_content[:4000]
            
            prompt = f"请分析以下PDF文档内容并总结关键信息：\n\n{text_content}"
            
            response = ollama.chat(
                model=model,
                messages=[{'role': 'user', 'content': prompt}]
            )
            
            return response['message']['content']
        except Exception as e:
            return f"使用模型 {model} 分析PDF时出错: {str(e)}"
    
    def analyze_excel_with_model(self, excel_path, model):
        """使用指定模型分析Excel文件"""
        try:
            # 读取Excel文件的所有工作表
            xl_file = pd.ExcelFile(excel_path)
            analysis_results = {}
            
            for sheet_name in xl_file.sheet_names:
                df = pd.read_excel(excel_path, sheet_name=sheet_name)
                
                # 获取基本统计信息
                stats = {
                    'shape': df.shape,
                    'columns': list(df.columns),
                    'head': df.head().to_dict(),
                    'info': str(df.info(buf=io.StringIO())),
                    'describe': df.describe().to_dict() if not df.empty else {}
                }
                
                prompt = f"""
                请分析以下Excel工作表 '{sheet_name}' 的数据：
                形状: {stats['shape']}
                列名: {stats['columns']}
                前几行数据: {json.dumps(stats['head'], ensure_ascii=False, indent=2)}
                数据描述: {json.dumps(stats['describe'], ensure_ascii=False, indent=2)}
                
                请提供详细的数据分析和洞察。
                """
                
                response = ollama.chat(
                    model=model,
                    messages=[{'role': 'user', 'content': prompt}]
                )
                
                analysis_results[sheet_name] = response['message']['content']
                
            return "\n\n".join([f"工作表 {sheet}: {analysis}" for sheet, analysis in analysis_results.items()])
        except Exception as e:
            return f"使用模型 {model} 分析Excel时出错: {str(e)}"
    
    def combine_analyses(self, analyses):
        """结合多个模型的分析结果"""
        combined_prompt = "以下是不同AI模型对同一文件的分析结果，请综合这些信息提供一个全面准确的分析报告：\n\n"
        for i, analysis in enumerate(analyses):
            combined_prompt += f"模型 {i+1} 分析:\n{analysis}\n\n"
        
        # 使用第一个可用模型整合分析结果
        try:
            response = ollama.chat(
                model=self.models[0],
                messages=[{'role': 'user', 'content': combined_prompt}]
            )
            return response['message']['content']
        except Exception as e:
            # 如果整合失败，简单合并所有分析结果
            return "\n\n".join(analyses)
    
    def analyze_file(self, file_path):
        """分析单个文件"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']:
            # 图像文件分析
            analyses = []
            for model in self.models:
                analysis = self.analyze_image_with_model(file_path, model)
                analyses.append(f"模型 {model} 分析结果:\n{analysis}")
                
        elif file_ext == '.pdf':
            # PDF文件分析
            analyses = []
            for model in self.models:
                analysis = self.analyze_pdf_with_model(file_path, model)
                analyses.append(f"模型 {model} 分析结果:\n{analysis}")
                
        elif file_ext in ['.xls', '.xlsx']:
            # Excel文件分析
            analyses = []
            for model in self.models:
                analysis = self.analyze_excel_with_model(file_path, model)
                analyses.append(f"模型 {model} 分析结果:\n{analysis}")
                
        else:
            return f"不支持的文件类型: {file_ext}"
        
        # 组合多个模型的分析结果
        combined_analysis = self.combine_analyses(analyses)
        return combined_analysis
    
    def analyze_directory(self, directory_path, output_doc_path):
        """分析目录下所有支持的文件并生成Word文档报告"""
        document = Document()
        document.add_heading('文件分析报告', 0)
        
        # 遍历目录中的所有文件
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = os.path.splitext(file)[1].lower()
                
                # 检查是否为支持的文件类型
                if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp', '.pdf', '.xls', '.xlsx']:
                    print(f"正在分析文件: {file_path}")
                    
                    # 添加文件标题到文档
                    document.add_heading(f'文件: {file}', level=1)
                    
                    # 执行分析
                    analysis_result = self.analyze_file(file_path)
                    
                    # 添加分析结果到文档
                    document.add_paragraph(analysis_result)
                    
                    # 如果是图片文件，同时插入图片
                    if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']:
                        try:
                            document.add_picture(file_path, width=Inches(4))
                        except Exception as e:
                            print(f"无法插入图片 {file_path}: {str(e)}")
                    
                    # 添加分隔线
                    document.add_paragraph("\n" + "="*50 + "\n")
        
        # 保存文档
        document.save(output_doc_path)
        print(f"分析报告已保存至: {output_doc_path}")


# 使用示例
if __name__ == "__main__":
    # 创建分析器实例，指定使用的模型
    analyzer = FileAnalyzer(models=['llama3.2', 'gemma2:2b', 'mistral:7b'])
    
    # 分析目录并生成报告
    # 注意：请确保Ollama服务正在运行，并且指定的模型已经下载
    analyzer.analyze_directory('./input_files', './analysis_report.docx')
import subprocess
import sys
import os
from file_analyzer import FileAnalyzer

def check_ollama_models():
    """检查Ollama模型是否已安装"""
    required_models = ['llama3.2', 'gemma2:2b', 'mistral:7b']
    missing_models = []
    
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        installed_models = [line.split()[0] for line in result.stdout.strip().split('\n')[1:] if line]
        
        for model in required_models:
            if model not in installed_models:
                missing_models.append(model)
                
        return missing_models
    except FileNotFoundError:
        print("错误: Ollama未安装或未在PATH中找到")
        return required_models  # 返回全部作为缺失模型

def install_missing_models(missing_models):
    """安装缺失的Ollama模型"""
    if not missing_models:
        print("所有必需的模型都已安装")
        return True
        
    print(f"正在安装缺失的模型: {missing_models}")
    for model in missing_models:
        print(f"正在下载模型 {model}...")
        try:
            subprocess.run(['ollama', 'pull', model], check=True)
            print(f"模型 {model} 安装成功")
        except subprocess.CalledProcessError:
            print(f"模型 {model} 安装失败")
            return False
            
    return True

def main():
    # 检查Ollama服务是否运行
    try:
        subprocess.run(['ollama', 'list'], check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("错误: Ollama服务未运行，请先启动Ollama服务")
        print("启动命令: ollama serve")
        sys.exit(1)
    
    # 检查所需模型
    missing_models = check_ollama_models()
    if missing_models:
        print(f"检测到缺失的模型: {missing_models}")
        response = input("是否自动安装? (y/n): ")
        if response.lower() == 'y':
            if not install_missing_models(missing_models):
                print("模型安装失败，程序退出")
                sys.exit(1)
        else:
            print("缺少必需的模型，程序退出")
            sys.exit(1)
    
    # 创建分析器实例
    analyzer = FileAnalyzer(models=['llama3.2', 'gemma2:2b', 'mistral:7b'])
    
    # 确保输入目录存在
    input_dir = './input_files'
    if not os.path.exists(input_dir):
        os.makedirs(input_dir)
        print(f"已创建输入目录: {input_dir}")
        print("请将需要分析的文件放入此目录，然后重新运行程序")
        return
    
    # 检查输入目录是否包含文件
    files = os.listdir(input_dir)
    if not files:
        print(f"输入目录 {input_dir} 为空，请添加需要分析的文件")
        return
    
    print(f"在 {input_dir} 中发现以下文件:")
    for file in files:
        print(f"- {file}")
    
    # 开始分析
    output_path = './analysis_report.docx'
    print(f"\n开始分析文件，结果将保存到 {output_path}")
    analyzer.analyze_directory(input_dir, output_path)
    print("分析完成!")

if __name__ == "__main__":
    main()
# 文件内容分析工具

本项目使用本地Ollama模型对目录下的文件进行内容分析，支持图片、PDF和Excel文件格式，并将分析结果输出为Word文档。

## 功能特点

1. 支持多种文件格式分析（图片、PDF、Excel）
2. 使用多个Ollama模型组合完成分析任务
3. 将分析结果导出为Word文档格式
4. 自动整合多个模型的分析结果

## 技术栈

- Python
- Ollama（本地大语言模型）
- python-docx（Word文档生成）
- PyMuPDF（PDF处理）
- pandas（Excel处理）
- Pillow（图像处理）

## 模型配置

本项目使用以下三个Ollama模型进行组合分析：

1. llama3.2 (Llama系列模型)
2. gemma2:2b (Google Gemma系列模型)
3. mistral:7b (Mistral系列模型)

这些模型总参数量约在8B左右，通过多模型协作提高分析准确性。

## 使用方法

### 1. 启动Ollama服务

```bash
ollama serve
```

### 2. 准备待分析文件

将需要分析的图片、PDF或Excel文件放入 `input_files` 目录中。

### 3. 运行分析

```bash
python run_analysis.py
```

脚本会自动检查所需的Ollama模型是否已安装，如未安装会提示是否自动下载。完成后会分析 `input_files` 目录中的所有支持文件，并将结果保存为 `analysis_report.docx`。

## 输出格式

- Word文档包含每个文件的详细分析结果
- 对于图片文件，在分析结果后还会插入原图
- 每个文件的分析结果用分隔线分开
- 综合多个模型的分析结果，提供更准确的结论

## 注意事项

1. 请确保Ollama服务正在运行
2. 首次运行时可能需要下载模型文件
3. 大文件（特别是PDF和Excel）可能需要较长时间分析
4. 图片文件会直接嵌入到Word文档中
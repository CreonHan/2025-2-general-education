# 科研龙虾 AI Agent 配置与运行指南

本指南旨在指导如何搭建和配置一个自动化的 AI 科研智能体（例如 **OpenClaw** 或 Sakana AI 的 **AI Scientist**），使其能够在本地环境下闭环运行，并自动生成符合学术规范的论文及中间结果。

---

## 1. 软件环境与依赖项

在开始之前，请确保已安装以下基础环境：
- **Python**: 推荐使用 3.10 至 3.12 版本。
- **LaTeX 编译环境**:
  - Windows 用户推荐安装 **TeX Live** 或 **MiKTeX**，并确保 `pdflatex` 已加入系统的环境变量 `PATH` 中。
- **Git**: 用于克隆相关的开源智能体仓库。

---

## 2. 工具链配置步骤

### 步骤 2.1: 克隆开源 AI 科研框架
以 Sakana AI 的开源科研智能体 **AI Scientist** 为例（或社区的 **OpenClaw**）：
```bash
git clone https://github.com/SakanaAI/AI-Scientist.git
cd AI-Scientist
```

### 步骤 2.2: 创建虚拟环境并安装 Python 依赖
```bash
# 使用 conda 创建虚拟环境
conda create -n ai_scientist python=3.11 -y
conda activate ai_scientist

# 安装依赖
pip install -r requirements.txt
```

### 步骤 2.3: 配置 API Key 和环境变量
为了使智能体能够调用大语言模型，需在根目录下创建 `.env` 文件或配置系统环境变量：
```ini
# 配置 OpenAI / DeepSeek / 阿里千问 API Key
OPENAI_API_KEY="your-api-key-here"
OPENAI_API_BASE="https://api.openai.com/v1" # 或国内镜像站地址

# 如果使用阿里通义千问
DASHSCOPE_API_KEY="your-dashscope-key-here"
```

---

## 3. 运行闭环实验与论文生成

### 步骤 3.1: 启动 Idea 生成与实验设计
运行以下命令启动智能体，输入我们在 `research_ideas.json` 中配置的课题：
```bash
python run_scientist.py --model gpt-4o-mini --experiment tcm_prompt_engineering --num-ideas 1
```

### 步骤 3.2: 智能体自动执行闭环
在启动后，智能体将开始自主运行：
1. **文献调研**: 自动调用 Semantic Scholar API 检索与 TCM / Prompt Engineering 相关的论文，并写入 LaTeX 引用数据库。
2. **实验执行**: 自动在 `workspace/tcm_prompt_engineering/` 目录下生成 `run.py` 脚本，并调用 Python 解释器运行实验（对中医病例进行推理测试并记录 Accuracy）。
3. **数据可视化**: 运行成功后，自动生成 `results.png` 和数据表格。
4. **论文撰写**: 基于 LaTeX 模板，将结果填入论文正文，并自动补全 Intro, Method, Discussion 等章节。

### 步骤 3.3: 编译最终论文
智能体最终会输出一个包含 LaTeX 源码和编译结果的包。如果在运行时编译失败，你可以在本地的 LaTeX 编译器中手动编译：
```bash
cd workspace/tcm_prompt_engineering/latex
pdflatex template.tex
bibtex template
pdflatex template.tex
pdflatex template.tex
```
编译成功后，即可在当前目录获得最终生成的 PDF 论文 `paper.pdf`。

---

## 4. 提交物核对清单
确保你打包的文件中包含以下内容：
1. `workspace/logs/` (完整的 AI 智能体运行推理日志，用以证明全自动闭环生成过程)
2. `workspace/src/` (AI 自动编写的实验代码、画图脚本)
3. `workspace/results/` (实验跑出的 CSV 数据、Matplotlib 柱状图/折线图)
4. `workspace/paper.pdf` (编译出的精美 PDF 学术论文)

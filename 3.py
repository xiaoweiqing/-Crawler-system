import os
import subprocess

# --- 配置：你的目标文件夹 ---
TARGET_DIR = "/mnt/data/study"

# --- 资源列表：(资源名, 下载地址/克隆地址, 类型) ---
RESOURCES = [
    # 1. AI 圣经《Deep Learning》官方 PDF 版本 (Ian Goodfellow 等著)
    ("Deep_Learning_Book.pdf", "https://github.com/janishar/mit-deep-learning-book-pdf/raw/master/complete-book.pdf", "file"),
    
    # 2. 《Hands-On Machine Learning》第3版 官方代码库
    ("Hands-On-ML-Code", "https://github.com/ageron/handson-ml3.git", "repo"),
    
    # 3. 《从零构建大模型 (LLMs from Scratch)》代码与笔记
    ("LLMs-from-scratch", "https://github.com/rasbt/LLMs-from-scratch.git", "repo"),
    
    # 4. 斯坦福大学 CS224N (自然语言处理) 讲义
    ("Stanford_NLP_Notes.pdf", "https://web.stanford.edu/class/cs224n/readings/cs224n-2019-notes01-wordvecs1.pdf", "file")
]

def setup_study_dir():
    if not os.path.exists(TARGET_DIR):
        print(f"📂 正在创建目录: {TARGET_DIR}")
        os.makedirs(TARGET_DIR, exist_ok=True)
    os.chdir(TARGET_DIR)

def harvest():
    setup_study_dir()
    print(f"🚀 开始收割 AI 资源到 {TARGET_DIR} ...\n")

    for name, url, rtype in RESOURCES:
        if rtype == "file":
            print(f"📥 正在下载 PDF: {name}...")
            # 使用你最熟悉的 aria2c，并指定下载路径
            cmd = f"aria2c -c -s 16 -x 16 -o '{name}' '{url}'"
        else:
            print(f"🌱 正在克隆代码仓库: {name}...")
            if os.path.exists(name):
                print(f"⚠️ {name} 已存在，跳过。")
                continue
            cmd = f"git clone --depth 1 '{url}' '{name}'"
        
        subprocess.run(cmd, shell=True)

    print("\n✅ 资源收割完成！现在你可以查看 /mnt/data/study/ 文件夹了。")

if __name__ == "__main__":
    harvest()

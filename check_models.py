import os
import google.generativeai as genai
from dotenv import load_dotenv

# 加载 .env 文件中的所有环境变量 (包括 API 密钥和代理设置)
load_dotenv()

# 检查并打印代理设置，方便调试
http_proxy = os.getenv("HTTP_PROXY")
https_proxy = os.getenv("HTTPS_PROXY")

if http_proxy or https_proxy:
    print(f"检测到代理设置:")
    if http_proxy:
        print(f"  - HTTP_PROXY: {http_proxy}")
    if https_proxy:
        print(f"  - HTTPS_PROXY: {https_proxy}")
    print("-" * 20)
else:
    print("未检测到代理设置，将尝试直接连接。\n")


# 从环境中获取 API 密钥并配置 SDK
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("错误：请确保在 .env 文件中设置了 GOOGLE_API_KEY")
else:
    genai.configure(api_key=api_key)

    print("正在通过代理查询可用的模型...\n")
    try:
        # 循环遍历并打印所有可用模型
        # 这个 API 调用会自动使用上面加载的环境变量中的代理
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"- {model.name}")
        
        print("\n查询完成。")

    except Exception as e:
        print(f"发生错误：{e}")
        print("\n请检查：")
        print("1. 您的代理软件是否正在运行并且端口设置正确？")
        print("2. 您的 API 密钥是否有效并且已启用 Generative Language API？ (解决403权限问题)")
        print("3. 您的网络连接是否正常？")

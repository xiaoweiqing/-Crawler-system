import requests
import re
import socket
import time
import base64
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, unquote

# --- 配置区 ---
TIMEOUT = 1.5       # 严格的超时时间，只留最快的
THREADS = 150       # 高并发测速
MAX_TEST_LIMIT = 50000 
OUTPUT_FILE = "web_nodes_ranked.txt"

# 过滤关键字
EXCLUDE_KWS = ['HK', 'TW', 'CN', '香港', '台湾', '中国', '回国', 'RELAY']

# 【核心改变】：目标源不再是 GitHub，而是各类公开网页、博客、Pastebin 和 TG Web端
WEB_SOURCES = [
    # --- 高质量 Telegram 频道的 Web 预览端 (无需科学上网或TG账号即可爬取HTML) ---
    "https://t.me/s/v2ray_share",
    "https://t.me/s/freefq",
    "https://t.me/s/v2ray_free_conf",
    "https://t.me/s/V2ray_Alpha",
    "https://t.me/s/freessrnode",
    "https://t.me/s/Outline_Vpn",
    
    # --- 公开的 Pastebin / 节点分享博客博客 / 论坛 ---
    "https://pastebin.com/raw/xxxxxx", # 示例：你可以手动把找到的 pastebin 链接放这里
    "https://v2rayse.com/v2ray-free-v2ray/", # 一些专门更新节点的网站
    "https://fq.lonxin.net/", 
    
    # --- 聚合订阅转换器（通常包含海量节点）---
    "https://sub.v1.mk/sub?target=v2ray&url=https%3A%2F%2Fraw.githubusercontent.com%2Ffreefq%2Ffree%2Fmaster%2Fv2ray&insert=false",
]

# 用于匹配所有主流代理协议的正则表达式 (排除了 HTML 标签的干扰)
NODE_REGEX = re.compile(r'(?:vless|vmess|trojan|ss|ssr|hysteria2)://[^\s<>"\'&]+')

def dirty_decode(data):
    """尝试解密 Base64（如果抓到的是一整串密文）"""
    try:
        cleaned = re.sub(r'[^a-zA-Z0-9+/=]', '', data)
        missing_padding = len(cleaned) % 4
        if missing_padding:
            cleaned += '=' * (4 - missing_padding)
        return base64.b64decode(cleaned).decode('utf-8', errors='ignore')
    except:
        return data

def scrape_webpage(url):
    """深度抓取网页并提取节点"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
    }
    nodes = []
    try:
        res = requests.get(url, headers=headers, timeout=15)
        if res.status_code == 200:
            # 1. 先尝试直接在纯文本/HTML源码中用正则找
            raw_text = res.text
            found = NODE_REGEX.findall(raw_text)
            
            # 2. 如果没找到，可能是网页内容被 Base64 编码了（常见于订阅链接）
            if not found:
                soup = BeautifulSoup(raw_text, 'html.parser')
                text_content = soup.get_text()
                decoded = dirty_decode(text_content)
                found = NODE_REGEX.findall(decoded)
            
            # 清理抓取到的链接（去掉可能附带的乱码）
            for link in found:
                # 过滤掉不规范的尾部字符
                clean_link = link.split('<')[0].split('"')[0].split(')')[0]
                nodes.append(clean_link)
                
        return list(set(nodes))
    except Exception as e:
        print(f"   ❌ 抓取失败: {url[:40]}... ({e})")
        return []

def get_node_latency(link):
    """并发测速模块"""
    label = unquote(link).upper()
    if any(kw in label for kw in EXCLUDE_KWS):
        return None
    try:
        parsed = urlparse(link)
        netloc = parsed.netloc
        if "@" in netloc: netloc = netloc.split("@")[-1]
        host_port = netloc.split("?")[0].split("#")[0]
        
        if ":" not in host_port: return None
        host, port = host_port.split(":")
        
        start_time = time.time()
        with socket.create_connection((host, int(port)), timeout=TIMEOUT):
            latency = (time.time() - start_time) * 1000
            return (latency, link)
    except:
        return None

def main():
    print(f"🚀 [阶段 1] 跨网域抓取：正在扫描 {len(WEB_SOURCES)} 个非 GitHub 来源...")
    all_raw = []
    
    # 逐个抓取网页
    for url in WEB_SOURCES:
        nodes = scrape_webpage(url)
        if nodes:
            print(f"   ✅ 在 {url[:45]}... 中挖掘到 {len(nodes):>4} 个节点")
            all_raw.extend(nodes)

    # 去重
    unique_links = list(set(all_raw))
    print(f"\n📊 [阶段 2] 累计获得全网去重节点: {len(unique_links)} 个")
    
    if not unique_links:
        print("没有抓取到节点，请检查网络或更新目标网址。")
        return

    test_queue = unique_links[:MAX_TEST_LIMIT]
    print(f"⚡ [阶段 3] 启动深层测速，并发线程 {THREADS} ...")

    results = []
    with ThreadPoolExecutor(max_workers=THREADS) as executor:
        raw_results = list(executor.map(get_node_latency, test_queue))
        results = [r for r in raw_results if r is not None]

    # 按延迟排序
    results.sort(key=lambda x: x[0])

    # 写入文件
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for latency, link in results:
            f.write(link + "\n")

    print("\n" + "="*50)
    print(f"🏆 网页抓取与测速完成！")
    print(f"🟢 存活节点数量: {len(results)}")
    print(f"🥇 最快节点延迟: {int(results[0][0]) if results else 'N/A'} ms")
    print(f"📁 结果已保存至: {OUTPUT_FILE}")
    print("="*50)

if __name__ == "__main__":
    main()

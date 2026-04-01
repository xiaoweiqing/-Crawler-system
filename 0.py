import requests
import base64
import re
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, unquote

# --- 🔥 配置区域 🔥 ---
TIMEOUT = 4.0             # 放宽超时时间，防止漏掉高延迟但能用的美国节点
THREADS = 500             # 暴力线程数，处理大量节点
MAX_TEST_LIMIT = 50000    # 几乎不设上限，有多少测多少
OUTPUT_FILE = "massive_nodes.txt"

# ⛔ 绝对不要的关键词 (黑名单)
BLACKLIST_KEYWORDS = [
    'HK', 'TW', 'CN', 'China', 'Hong Kong', 'Taiwan', '回国',
    'mibei', '米贝', 'stairnode', 'oneclick', 'vpnkeys', 
    'shop', 'website', '推广', '群', 'tg', '@', '网址', '加群', '教程',
    'BGP', 'IPLC', 'GIA' # 这些在免费节点里通常是假的或者是引流广告
]

# 🌍 暴力抓取源 (包含大量聚合源)
SOURCES = [
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/base64/mix",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub1.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub2.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub3.txt",
    "https://raw.githubusercontent.com/ermaozi/get_subscribe/main/subscribe/v2ray.txt",
    "https://raw.githubusercontent.com/tbbatbb/Proxy/main/v2ray.txt",
    "https://raw.githubusercontent.com/vpei/free-node/master/v2ray.txt",
    "https://raw.githubusercontent.com/ripaojiedian/freenode/main/v2ray",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/V2RAY_RAW.txt",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/EternityAir",
    "https://raw.githubusercontent.com/Pawdroid/Free-nodes/main/node",
    "https://raw.githubusercontent.com/aiboboxx/v2rayfree/main/v2",
    "https://raw.githubusercontent.com/ts-sf/fly/main/v2",
    "https://raw.githubusercontent.com/xiyaowen/node/main/link",
    "https://raw.githubusercontent.com/Jsnzkpg/Jsnzkpg/Jsnzkpg/Jsnzkpg",
    "https://raw.githubusercontent.com/open-proxy/proxy-list/main/v2ray",
    "https://raw.githubusercontent.com/sfc9982/free-v2ray-nodes/main/dist/v2ray.txt",
    "https://raw.githubusercontent.com/peasoft/NoMoreWalls/master/list_raw.txt",
    "https://raw.githubusercontent.com/snakem982/Proxies/main/v2ray",
    "https://raw.githubusercontent.com/anaer/Sub/main/clash.yaml",
    "https://raw.githubusercontent.com/mksshare/mksshare.github.io/main/v2ray.txt",
    "https://raw.githubusercontent.com/free18/v2ray/master/v2ray.txt",
    "https://raw.githubusercontent.com/snakem982/Proxies/main/vmess",
    "https://raw.githubusercontent.com/snakem982/Proxies/main/vless",
    "https://raw.githubusercontent.com/ObcbO/v2ray/main/v2ray",
    "https://raw.githubusercontent.com/learnhard-cn/free_proxy_ss/main/v2ray/v2ray.txt"
]

def dirty_decode(data):
    """暴力解码 Base64"""
    try:
        data = data.replace(" ", "").replace("\n", "").replace("\r", "")
        # 补全 padding
        missing_padding = len(data) % 4
        if missing_padding:
            data += '=' * (4 - missing_padding)
        return base64.b64decode(data).decode('utf-8', errors='ignore')
    except:
        return data

def has_chinese(text):
    """检测是否包含中文字符"""
    return bool(re.search(r'[\u4e00-\u9fa5]', text))

def extract_links(text):
    """从混乱的文本中提取所有 vless/vmess/trojan 链接"""
    # 1. 尝试直接正则匹配链接
    pattern = r'(?:vless|vmess|trojan|ss|ssr)://[a-zA-Z0-9-._~:/?#@!$&\'()*+,;=%]+'
    links = re.findall(pattern, text)
    
    # 2. 如果看起来像 base64，尝试解码后再匹配
    if len(links) < 5: 
        decoded = dirty_decode(text)
        links_decoded = re.findall(pattern, decoded)
        links.extend(links_decoded)
    
    return links

def check_node_task(link):
    """任务：检查单个节点 (过滤名称 + TCP Ping)"""
    try:
        # --- 1. 名称清洗 (Name Filtering) ---
        name = ""
        if "#" in link:
            # 提取 URL fragment 作为名字
            raw_name = link.split("#")[-1]
            try:
                name = unquote(raw_name)
            except:
                name = raw_name
        
        # ❌ 过滤：有中文直接扔
        if has_chinese(name):
            return None

        # ❌ 过滤：包含垃圾关键词直接扔
        name_upper = name.upper()
        for kw in BLACKLIST_KEYWORDS:
            if kw.upper() in name_upper:
                return None

        # --- 2. 地址解析 (Parsing) ---
        parsed = urlparse(link)
        netloc = parsed.netloc
        if "@" in netloc: 
            netloc = netloc.split("@")[-1]
        
        host_port = netloc.split("?")[0].split("#")[0]
        
        if ":" not in host_port:
            # 尝试处理 ipv6 [xx]:port 格式
            if "]:" in host_port:
                parts = host_port.split("]:")
                host = parts[0] + "]"
                port_str = parts[1]
            else:
                return None
        else:
            host, port_str = host_port.split(":")
            
        # 端口必须是数字
        if not port_str.isdigit():
            return None
        port = int(port_str)

        # --- 3. TCP 握手 (Ping) ---
        # 只有真正握手成功的才算活着
        start_time = time.time()
        with socket.create_connection((host, port), timeout=TIMEOUT):
            latency = (time.time() - start_time) * 1000
            return (latency, link)

    except Exception:
        return None

def main():
    print("🚀 正在启动暴力爬取模式...")
    print(f"🌍 目标: 抓取尽可能多的节点，去除中文/mibei，保留能连通的节点")
    print("-" * 50)
    
    all_raw_links = []
    
    # --- 第一步：多线程下载订阅源 ---
    def fetch_source(url):
        try:
            print(f"   Downloading: {url[:40]}...")
            resp = requests.get(url, timeout=15)
            if resp.status_code == 200:
                return extract_links(resp.text)
        except:
            return []
        return []

    with ThreadPoolExecutor(max_workers=30) as downloader:
        results = downloader.map(fetch_source, SOURCES)
        for res in results:
            if res:
                all_raw_links.extend(res)

    # 去重
    unique_links = list(set(all_raw_links))
    total_count = len(unique_links)
    print(f"\n📊 原始数据获取完毕: 共找到 {total_count} 个潜在节点")
    
    if total_count == 0:
        print("❌ 错误: 没抓到任何节点，请检查网络是否能访问 GitHub。")
        return

    # --- 第二步：多线程清洗 + 测试 ---
    print(f"⚡ 正在使用 {THREADS} 个线程进行清洗和测试 (这可能需要 1-2 分钟)...")
    
    valid_nodes = []
    # 如果数量太大，限制一下，但你说要几千个，这里设个大限制
    process_queue = unique_links[:MAX_TEST_LIMIT]

    with ThreadPoolExecutor(max_workers=THREADS) as tester:
        # map 返回是有序的，但我们需要过滤 None
        results = list(tester.map(check_node_task, process_queue))
        valid_nodes = [r for r in results if r is not None]

    # 按延迟排序
    valid_nodes.sort(key=lambda x: x[0])

    # --- 第三步：保存 ---
    if not valid_nodes:
        print("❌ 悲剧了：没有节点通过筛选。") 
        print("建议：可能是网络环境完全屏蔽了这些 IP，或者过滤条件(不要中文)把能用的都杀光了。")
        return

    print("\n" + "="*50)
    print(f"🏆 最终结果:")
    print(f"📥 原始抓取: {total_count}")
    print(f"🟢 存活且符合要求: {len(valid_nodes)} 个")
    print(f"💾 已保存到: {OUTPUT_FILE}")
    print("="*50)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for lat, link in valid_nodes:
            f.write(link + "\n")
            
    print("👉 现在的节点应该非常多了。请导入 NekoBox -> 右键 -> Url Test 筛选真假。")

if __name__ == "__main__":
    main()

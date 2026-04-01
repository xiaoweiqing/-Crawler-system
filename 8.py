import requests
import base64
import re
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, unquote

# --- CONFIGURATION ---
TIMEOUT = 1.5       # Strict timeout to find ONLY fast nodes
THREADS = 150       # High concurrency for massive lists

# 【修改点1】将测试上限提高到 50000，相当于不限制，抓到多少测多少
MAX_TEST_LIMIT = 50000 

OUTPUT_FILE = "best_nodes_ranked.txt"

# Region Exclusion (We still remove HK/TW/CN if detected)
EXCLUDE_KWS = ['HK', 'TW', 'CN', '香港', '台湾', '中国', '回国', 'RELAY']

# 【修改点2】扩大搜索范围，专门加入了带有国家简称、Telegram频道聚合的高质量源
SOURCES = [
    # === 核心聚合源（最容易出现你图片里那种 @xxx::NL 或 FR-xxx 格式的节点） ===
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/base64/mix",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/EternityAirConfig64.txt",
    "https://raw.githubusercontent.com/yebekhe/ConfigCollector/main/sub/mix",
    
    # === 高质量混合源（自带大量欧美节点和英文标签） ===
    "https://raw.githubusercontent.com/roster0/v2ray/main/list",
    "https://raw.githubusercontent.com/mfuu/v2ray/master/v2ray",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub1.txt",
    "https://raw.githubusercontent.com/ermaozi/get_subscribe/main/subscribe/v2ray.txt",
    
    # === 经典大容量源（确保基数足够大） ===
    "https://raw.githubusercontent.com/LonUp/NodeList/main/V2RAY/V2RAY_BASE64.txt",
    "https://raw.githubusercontent.com/freefq/free/master/v2ray",
    "https://raw.githubusercontent.com/mueiba/free-nodes/main/nodes",
    "https://raw.githubusercontent.com/tbbatbb/Proxy/main/v2ray.txt",
    "https://raw.githubusercontent.com/vpei/free-node/master/v2ray.txt",
    "https://raw.githubusercontent.com/Every-In/Daily-Node/main/Sub/v2ray.txt",
    "https://raw.githubusercontent.com/Epodonios/v2ray-configs/main/All_Configs_Sub.txt",
    "https://raw.githubusercontent.com/ripaojiedian/freenode/main/v2ray",
    "https://gitlab.com/free547/free-v2ray/-/raw/main/v2ray.txt",
    "https://raw.githubusercontent.com/Pawdroid/Free-nodes/main/node",
    "https://raw.githubusercontent.com/aiboboxx/v2rayfree/main/v2ray",
    "https://raw.githubusercontent.com/ts-tianjiao/free_proxy/main/v2ray.txt",
    "https://raw.githubusercontent.com/LearnHard-CN/free_proxy_ss/main/v2ray/v2ray.txt",
    "https://raw.githubusercontent.com/sagit-io/v2ray-configs/master/wulabing_v2ray.txt"
]

def dirty_decode(data):
    """Robust base64 decoder for messy web data"""
    try:
        # Remove any non-base64 characters
        cleaned = re.sub(r'[^a-zA-Z0-9+/=]', '', data)
        missing_padding = len(cleaned) % 4
        if missing_padding:
            cleaned += '=' * (4 - missing_padding)
        return base64.b64decode(cleaned).decode('utf-8', errors='ignore')
    except:
        return data

def get_node_latency(link):
    """Tests node and returns (latency, link)"""
    # 1. Quick Exclusion Filter
    label = unquote(link).upper()
    if any(kw in label for kw in EXCLUDE_KWS):
        return None

    try:
        # 2. Parse Host and Port
        parsed = urlparse(link)
        netloc = parsed.netloc
        if "@" in netloc: netloc = netloc.split("@")[-1]
        host_port = netloc.split("?")[0].split("#")[0]
        
        if ":" not in host_port: return None
        host, port = host_port.split(":")
        
        # 3. Measure Latency (Time to TCP Handshake)
        start_time = time.time()
        with socket.create_connection((host, int(port)), timeout=TIMEOUT):
            latency = (time.time() - start_time) * 1000
            return (latency, link)
    except:
        return None

def main():
    print(f"🚀 [Phase 1] Expanding Scope: Fetching from {len(SOURCES)} sources...")
    all_raw = []
    
    for url in SOURCES:
        try:
            res = requests.get(url, timeout=10)
            if res.status_code == 200:
                # Decode the content
                decoded = dirty_decode(res.text)
                # Find all common protocols
                found = re.findall(r'(?:vless|vmess|trojan|ss|ssr)://[^\s|]+', decoded)
                if not found: # Try raw if decoding yielded nothing
                    found = re.findall(r'(?:vless|vmess|trojan|ss|ssr)://[^\s|]+', res.text)
                
                print(f"   ✅ Found {len(found):>5} nodes in {url[:40]}...")
                all_raw.extend(found)
        except Exception as e:
            print(f"   ❌ Failed to fetch {url[:40]}")

    # Remove duplicates
    unique_links = list(set(all_raw))
    print(f"\n📊 [Phase 2] Total Unique Nodes: {len(unique_links)}")
    
    # Take a manageable sample to test (Updated to MAX_TEST_LIMIT)
    test_queue = unique_links[:MAX_TEST_LIMIT]
    print(f"⚡ [Phase 3] Testing {len(test_queue)} nodes with {THREADS} threads...")
    print(f"   (This may take a moment due to high volume, please wait...)")

    results = []
    with ThreadPoolExecutor(max_workers=THREADS) as executor:
        # executor.map returns results in order; we filter the Nones
        raw_results = list(executor.map(get_node_latency, test_queue))
        results = [r for r in raw_results if r is not None]

    # Sort by Latency (Fastest first)
    results.sort(key=lambda x: x[0])

    # Save to file
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for latency, link in results:
            f.write(link + "\n")

    print("\n" + "="*50)
    print(f"🏆 COLLECTION & TESTING COMPLETE")
    print(f"🟢 Working Nodes Found: {len(results)}")
    print(f"🥇 Fastest Node Delay: {int(results[0][0]) if results else 'N/A'}ms")
    print(f"📁 Sorted File Saved: {OUTPUT_FILE}")
    print("="*50)
    print("Now import 'best_nodes_ranked.txt' and enjoy the speed.")

if __name__ == "__main__":
    main()

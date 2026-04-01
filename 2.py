import requests
import base64
import re
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, unquote

# --- 🔥 CONFIGURATION 🔥 ---
TIMEOUT = 2.0             # Reduced to 2s. If a node takes >2s to connect, it's not "quick".
THREADS = 500             # Keep high for speed
OUTPUT_FILE = "fast_nodes.txt"

# 🌍 SUPER SOURCES (Aggregators that contain thousands of links)
SOURCES = [
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/base64/mix",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/EternityAir",
    "https://raw.githubusercontent.com/ermaozi/get_subscribe/main/subscribe/v2ray.txt",
    "https://raw.githubusercontent.com/tbbatbb/Proxy/main/v2ray.txt",
    "https://raw.githubusercontent.com/aiboboxx/v2rayfree/main/v2",
    "https://raw.githubusercontent.com/ts-sf/fly/main/v2",
    "https://raw.githubusercontent.com/free18/v2ray/master/v2ray.txt",
    "https://raw.githubusercontent.com/xiyaowen/node/main/link",
    "https://raw.githubusercontent.com/learnhard-cn/free_proxy_ss/main/v2ray/v2ray.txt",
    "https://raw.githubusercontent.com/Pawdroid/Free-nodes/main/node",
    # Added new huge sources:
    "https://raw.githubusercontent.com/anaer/Sub/main/clash.yaml",
    "https://raw.githubusercontent.com/mksshare/mksshare.github.io/main/v2ray.txt",
    "https://raw.githubusercontent.com/snakem982/Proxies/main/v2ray",
]

# ⛔ IGNORE ONLY BROKEN/AD KEYWORDS (Allowed HK/TW/CN now for speed)
BLACKLIST_KEYWORDS = [
    'website', '推广', '群', 'tg', '@', '网址', '加群', '教程', 'shop'
]

def get_headers():
    """Fake Browser Headers to avoid getting blocked by GitHub"""
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

def dirty_decode(data):
    """Robust Base64 Decoding"""
    try:
        data = data.replace(" ", "").replace("\n", "").replace("\r", "")
        missing_padding = len(data) % 4
        if missing_padding:
            data += '=' * (4 - missing_padding)
        return base64.b64decode(data).decode('utf-8', errors='ignore')
    except:
        return data

def extract_links(text):
    """Extract vless/vmess/trojan/ss links"""
    pattern = r'(?:vless|vmess|trojan|ss|ssr)://[a-zA-Z0-9-._~:/?#@!$&\'()*+,;=%]+'
    links = re.findall(pattern, text)
    
    # Try decoding if few links found
    if len(links) < 5: 
        decoded = dirty_decode(text)
        links_decoded = re.findall(pattern, decoded)
        links.extend(links_decoded)
    
    return list(set(links)) # Deduplicate immediately

def check_node_task(link):
    """
    Task: Validate Node via TCP Ping.
    Logic Changed: We do NOT filter Chinese/HK/TW anymore because those are fast.
    """
    try:
        # 1. Parse Name (Optional filtering)
        name = "Unknown"
        if "#" in link:
            raw_name = link.split("#")[-1]
            try:
                name = unquote(raw_name)
            except:
                name = raw_name
        
        # Only remove spam/ads, keep everything else
        for kw in BLACKLIST_KEYWORDS:
            if kw.upper() in name.upper():
                return None

        # 2. Parse Host/Port
        parsed = urlparse(link)
        netloc = parsed.netloc
        if "@" in netloc: 
            netloc = netloc.split("@")[-1]
        
        host_port = netloc.split("?")[0].split("#")[0]
        
        if ":" not in host_port:
            if "]:" in host_port: # IPv6 support
                parts = host_port.split("]:")
                host = parts[0] + "]"
                port_str = parts[1]
            else:
                return None
        else:
            host, port_str = host_port.split(":")
            
        if not port_str.isdigit():
            return None
        port = int(port_str)

        # 3. TCP Ping (The Speed Check)
        start_time = time.time()
        # Create connection
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(TIMEOUT)
        result = s.connect_ex((host, port))
        s.close()

        if result == 0:
            latency = (time.time() - start_time) * 1000
            return (latency, link)
        else:
            return None

    except Exception:
        return None

def main():
    print("🚀 STARTING HIGH-SPEED CRAWLER...")
    print(f"⚡ Settings: Timeout={TIMEOUT}s | Threads={THREADS}")
    print("-" * 50)
    
    all_raw_links = []
    
    # --- Step 1: Download Sources ---
    def fetch_source(url):
        try:
            # Added Verify=False and Headers to fix connection errors
            resp = requests.get(url, headers=get_headers(), timeout=10, verify=False)
            if resp.status_code == 200:
                links = extract_links(resp.text)
                print(f"   ✅ Fetched {len(links)} nodes from {url[:30]}...")
                return links
        except Exception as e:
            print(f"   ❌ Failed {url[:30]}: {e}")
            return []
        return []

    # Disable SSL warnings
    requests.packages.urllib3.disable_warnings()

    with ThreadPoolExecutor(max_workers=20) as downloader:
        results = downloader.map(fetch_source, SOURCES)
        for res in results:
            if res:
                all_raw_links.extend(res)

    unique_links = list(set(all_raw_links))
    total_count = len(unique_links)
    print(f"\n📊 Total Raw Nodes Found: {total_count}")
    
    if total_count == 0:
        print("❌ No nodes found. Check your internet connection.")
        return

    # --- Step 2: Test Nodes ---
    print(f"⚡ Testing nodes (TCP Ping < {TIMEOUT}s)...")
    
    valid_nodes = []
    
    # Process in batches to save memory if list is huge
    with ThreadPoolExecutor(max_workers=THREADS) as tester:
        results = list(tester.map(check_node_task, unique_links))
        valid_nodes = [r for r in results if r is not None]

    # Sort by Latency (Fastest first)
    valid_nodes.sort(key=lambda x: x[0])

    # --- Step 3: Save ---
    if not valid_nodes:
        print("❌ No working nodes found.") 
        return

    print("\n" + "="*50)
    print(f"🏆 CRAWLING COMPLETE")
    print(f"🟢 Working Nodes: {len(valid_nodes)}")
    print(f"🚀 Fastest Node: {int(valid_nodes[0][0])}ms")
    print(f"💾 Saved to: {OUTPUT_FILE}")
    print("="*50)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for lat, link in valid_nodes:
            f.write(link + "\n")
            
    print("👉 Tip: Drag 'massive_nodes.txt' into v2rayN or NekoBox and run 'Real Delay Test'.")

if __name__ == "__main__":
    main()

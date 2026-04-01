import requests
import base64
import re
import socket
import time
import datetime
from concurrent.futures import ThreadPoolExecutor

# --- MODULE 1: CONFIGURATION ---
CONFIG = {
    "PROXIES": {
        "http": "http://127.0.0.1:7890", 
        "https": "http://127.0.0.1:7890"
    },
    "USE_PROXY": True,
    "TIMEOUT_TCP": 2.0,
    "TIMEOUT_FETCH": 10.0,
    "THREADS": 100,
    "OUTPUT_FILE": "best_nodes_ranked.txt",
    "MAX_TIME_DRIFT": 90,    # Seconds allowed before protocols like VMess break
    "HEADERS": {"User-Agent": "Mozilla/5.0 (X11; Fedora; Linux x86_64)"},
    "SOURCES": [
        "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/base64/mix",
        "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub1.txt",
        "https://raw.githubusercontent.com/LonUp/NodeList/main/V2RAY/V2RAY_BASE64.txt",
        "https://raw.githubusercontent.com/freefq/free/master/v2ray",
        "https://raw.githubusercontent.com/mueiba/free-nodes/main/nodes",
        "https://raw.githubusercontent.com/Pawdroid/Free-nodes/main/node"
    ]
}

# --- MODULE 2: UTILITIES & ENVIRONMENT AUDIT ---

def check_system_time_sync(session: requests.Session) -> bool:
    """
    Compares local system time against a World Time API.
    
    Why: Proxy protocols use timestamps for encryption tokens. 
    If drift > 90s, the node will appear 'Offline' even if it is fast.
    """
    try:
        print("🔍 Auditing System Time Sync...")
        # Use a highly reliable world-time API
        response = session.get("http://worldtimeapi.org/api/timezone/Etc/UTC", timeout=5)
        if response.status_code != 200:
            return True # Fail-safe: assume okay if API is down
            
        remote_utc = response.json()['unixtime']
        local_utc = time.time()
        drift = abs(remote_utc - local_utc)
        
        if drift > CONFIG["MAX_TIME_DRIFT"]:
            print(f"⚠️  CRITICAL TIME DRIFT: {drift:.2f} seconds!")
            print("   Nodes will likely fail authentication. Run: sudo timedatectl set-ntp true")
            return False
        
        print(f"✅ Time Sync Verified (Drift: {drift:.2f}s)")
        return True
    except Exception:
        print("⚠️  Could not reach Time API. Proceeding with caution...")
        return True

def robust_base64_decode(data: str) -> str:
    """Decodes messy web data by stripping non-base64 noise first."""
    try:
        cleaned = re.sub(r'[^a-zA-Z0-9+/=]', '', data)
        padding = len(cleaned) % 4
        if padding:
            cleaned += '=' * (4 - padding)
        return base64.b64decode(cleaned).decode('utf-8', errors='ignore')
    except Exception:
        return ""

def extract_nodes(text: str) -> list:
    """Finds proxy links. Using r'' (raw strings) to prevent Fedora/Linux syntax warnings."""
    pattern = r'(?:vless|vmess|trojan|ss|ssr)://[^\s|]+'
    return re.findall(pattern, text)

# --- MODULE 3: CORE LOGIC ---

def measure_latency(node_link: str) -> tuple:
    """TCP Handshake. Uses 'except Exception' to catch Fedora-specific OSError 113."""
    try:
        match = re.search(r'@([^:/]+):(\d+)', node_link)
        if not match:
            return None
        host, port = match.groups()
        
        start = time.perf_counter()
        # The 'with' context manager ensures the socket closes even if an error occurs.
        with socket.create_connection((host, int(port)), timeout=CONFIG["TIMEOUT_TCP"]):
            latency = (time.perf_counter() - start) * 1000
            return (latency, node_link)
    except Exception:
        return None

# --- MODULE 4: ORCHESTRATOR ---

def main():
    print("🚀 System Engineer Mode: Initializing Scraper + Time Guardian")
    
    with requests.Session() as session:
        if CONFIG["USE_PROXY"]:
            session.proxies.update(CONFIG["PROXIES"])
        
        # PHASE 0: Pre-Flight Audit
        if not check_system_time_sync(session):
            choice = input("❌ System time is incorrect. Continue anyway? (y/n): ")
            if choice.lower() != 'y': return

        # PHASE 1: Ingestion
        all_links = []
        for url in CONFIG["SOURCES"]:
            try:
                r = session.get(url, timeout=CONFIG["TIMEOUT_FETCH"], headers=CONFIG["HEADERS"])
                if r.status_code == 200:
                    raw = r.text
                    decoded = robust_base64_decode(raw)
                    all_links.extend(extract_nodes(raw))
                    all_links.extend(extract_nodes(decoded))
                    print(f"   [+] Scanned: {url[:35]}...")
            except Exception as e:
                print(f"   [-] Offline: {url[:25]}")
        
        all_links = list(set(all_links))
        print(f"📊 Dataset Size: {len(all_links)} links")

        # PHASE 2: Auditing (Producer-Consumer Threading)
        print(f"⚡ Benchmarking with {CONFIG['THREADS']} threads...")
        with ThreadPoolExecutor(max_workers=CONFIG["THREADS"]) as executor:
            raw_results = list(executor.map(measure_latency, all_links))
            results = [r for r in raw_results if r is not None]

    # PHASE 3: Rank & Export
    results.sort(key=lambda x: x[0])
    
    try:
        with open(CONFIG["OUTPUT_FILE"], "w", encoding="utf-8") as f:
            for latency, link in results:
                f.write(link + "\n")
        print(f"\n🏆 Success: {len(results)} working nodes verified.")
        print(f"📁 Asset Saved: {CONFIG['OUTPUT_FILE']}")
    except Exception as e:
        print(f"❌ Storage Error: {e}")

if __name__ == "__main__":
    main()

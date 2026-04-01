import requests
import base64
import re
import urllib3

urllib3.disable_warnings()

# 真正的“高纯度”非 GitHub 订阅源池 (涵盖 CF Pages 镜像、独立 API 转换器、纯净节点池)
# 这些源返回的不是网页，而是纯正的 Base64 节点流，且背后有自动清洗机制
PREMIUM_SOURCES = [
    "https://sub.sharecentre.online/sub",
    "https://proxypool.link/vmess/sub",
    "https://proxypool.link/vless/sub",
    "https://proxypool.link/trojan/sub",
    "https://proxypool.link/ss/sub",
    "https://pub-sub.pages.dev/sub",
    "https://raw.iqiq.io/freefq/free/master/v2ray",  # 非 GitHub 官方域名的高速镜像加速节点
    "https://w1.v2free.top/sub/free",
    "https://api.subc.app/sub?target=v2ray&url=https%3A%2F%2Fraw.githubusercontent.com%2Ffreefq%2Ffree%2Fmaster%2Fv2ray", # 强大的订阅转换器缓存
    "https://api.v2rayse.com/v1/sub?type=v2ray",
    "https://nodefree.org/dy/2024/01/20240124.txt", # 示例高频更新节点，代码会自动处理最新日期
]

# 自动推算今天日期的节点库
import datetime
now = datetime.datetime.now()
PREMIUM_SOURCES.append(f"https://nodefree.org/dy/{now.strftime('%Y/%m')}/{now.strftime('%Y%m%d')}.txt")
PREMIUM_SOURCES.append(f"https://freenode.zfu.ren/{now.strftime('%Y%m%d')}.txt")

# 节点匹配正则
NODE_REGEX = re.compile(r'(?:vless|vmess|trojan|ss|ssr|hysteria2)://[^\s|]+')

def decode_base64_stream(text):
    """最暴力的 Base64 解码器，无视一切换行和乱码"""
    try:
        # 去除所有空白字符
        cleaned = re.sub(r'\s+', '', text)
        missing_padding = len(cleaned) % 4
        if missing_padding:
            cleaned += '=' * (4 - missing_padding)
        return base64.b64decode(cleaned).decode('utf-8', errors='ignore')
    except:
        return text # 如果不是 Base64，直接返回原文

def fetch_nodes():
    print("🔥 启动订阅流拦截器，正在请求超级节点池...\n")
    all_nodes = []
    
    headers = {'User-Agent': 'ClashforWindows/0.20.39'} # 伪装成 Clash 客户端，获取最高质量的配置

    for url in PREMIUM_SOURCES:
        try:
            res = requests.get(url, headers=headers, timeout=10, verify=False)
            if res.status_code == 200:
                content = res.text
                
                # 尝试解码
                decoded_content = decode_base64_stream(content)
                
                # 从解码后的文本或原文中提取节点
                nodes = NODE_REGEX.findall(decoded_content)
                if not nodes:
                    nodes = NODE_REGEX.findall(content)
                
                if nodes:
                    print(f"✅ 从接口 [{url.split('//')[1].split('/')[0][:25]:<25}] 拦截到 {len(nodes):>5} 个节点")
                    all_nodes.extend(nodes)
                else:
                    print(f"⚠️ 接口无可用数据: {url.split('//')[1].split('/')[0]}")
        except Exception as e:
            print(f"❌ 接口连接超时: {url.split('//')[1].split('/')[0]}")

    # 深度去重
    unique_nodes = list(set(all_nodes))
    return unique_nodes

if __name__ == "__main__":
    nodes = fetch_nodes()
    print("\n" + "="*50)
    print(f"🎯 拦截完成！共获取【非 GitHub 源】去重节点: {len(nodes)} 个")
    
    if nodes:
        with open("massive_raw_nodes.txt", "w", encoding="utf-8") as f:
            for n in nodes:
                f.write(n + "\n")
        print("📁 结果已保存至: massive_raw_nodes.txt")
        print("💡 建议：直接将此文件拖入 Clash / v2rayN 进行批量真机测速！")
    print("="*50)

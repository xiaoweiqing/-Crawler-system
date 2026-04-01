import os
import subprocess

# Folder for your PDFs
TARGET_DIR = os.path.expanduser("~/Documents/The_Witcher_Library")

# The Archive.org identifier you found
BASE_URL = "https://archive.org/download/witcher2swordofdestiny"

# The specific PDF filenames from that page
# Note: I have renamed them for you so they are easy to find (01, 02, etc.)
RESOURCES = [
    ("01_The_Last_Wish.pdf", f"{BASE_URL}/%28Witcher%201%29The%20Last%20Wish.pdf"),
    ("01.5_Season_of_Storms.pdf", f"{BASE_URL}/%28Witcher%201.5%29%20Season%20of%20Storms%20.pdf"),
    ("02_Sword_of_Destiny.pdf", f"{BASE_URL}/%28Witcher%202%29%20Sword%20of%20destiny%20.pdf"),
    ("03_Blood_of_Elves.pdf", f"{BASE_URL}/%28Witcher%203%29%20Blood%20of%20elves.pdf"),
    ("04_Time_of_Contempt.pdf", f"{BASE_URL}/%28Witcher%204%29%20Time%20of%20Contempt.pdf"),
    ("05_Baptism_of_Fire.pdf", f"{BASE_URL}/%28Witcher%206%29%20Baptism%20of%20Fire.pdf"),
    ("06_The_Tower_of_the_Swallow.pdf", f"{BASE_URL}/%28Witcher%207%29%20The%20Tower%20of%20the%20Swallow.pdf"),
    ("07_The_Lady_of_the_Lake.pdf", f"{BASE_URL}/%28Witcher%208%29%20The%20Lady%20of%20the%20Lake.pdf"),
]

def download_pdfs():
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR, exist_ok=True)
    os.chdir(TARGET_DIR)

    print("🚀 Downloading the PDF collection (Classic 8 Books)...")
    
    for name, url in RESOURCES:
        if os.path.exists(name):
            print(f"✅ {name} already exists.")
            continue
            
        print(f"📥 Downloading {name}...")
        # aria2c with your preferred settings
        cmd = ["aria2c", "--no-proxy=true", "-c", "-s", "16", "-x", "16", "-o", name, url]
        subprocess.run(cmd)

if __name__ == "__main__":
    download_pdfs()
    print("\n📚 Done! Your PDF Library is complete.")

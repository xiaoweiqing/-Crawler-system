import os
import subprocess

# --- CONFIGURATION ---
# The folder where you want to save the books
TARGET_DIR = os.path.expanduser("~/Documents/The_Witcher_Library")

# The page you found (Identifier: witcher2swordofdestiny)
SOURCE_A = "https://archive.org/download/witcher2swordofdestiny"

# The newest 2025 book page (Identifier: crossroads-of-ravens-...)
SOURCE_B = "https://archive.org/download/crossroads-of-ravens-the-witcher-0.1-andrzej-sapkowski"

# List of files to download (EPUB format is best for English learning)
RESOURCES = [
    # From your provided page:
    ("01_The_Last_Wish.epub", f"{SOURCE_A}/%28Witcher%201%29The%20Last%20Wish.epub"),
    ("01.5_Season_of_Storms.epub", f"{SOURCE_A}/%28Witcher%201.5%29%20Season%20of%20Storms%20.epub"),
    ("02_Sword_of_Destiny.epub", f"{SOURCE_A}/%28Witcher%202%29%20Sword%20of%20destiny%20.epub"),
    ("03_Blood_of_Elves.epub", f"{SOURCE_A}/%28Witcher%203%29%20Blood%20of%20elves.epub"),
    ("04_Time_of_Contempt.epub", f"{SOURCE_A}/%28Witcher%204%29%20Time%20of%20Contempt.epub"),
    ("05_Baptism_of_Fire.epub", f"{SOURCE_A}/%28Witcher%206%29%20Baptism%20of%20Fire.epub"),
    ("06_The_Tower_of_the_Swallow.epub", f"{SOURCE_A}/%28Witcher%207%29%20The%20Tower%20of%20the%20Swallow.epub"),
    ("07_The_Lady_of_the_Lake.epub", f"{SOURCE_A}/%28Witcher%208%29%20The%20Lady%20of%20the%20Lake.epub"),
    
    # The Newest 2025 Book (from a separate archive source):
    ("00_Crossroads_of_Ravens.epub", f"{SOURCE_B}/Crossroads%20of%20Ravens%20%28The%20Witcher%2C%20%230.1%29%20by%20Andrzej%20Sapkowski.epub")
]

def harvest():
    # 1. Create the directory
    if not os.path.exists(TARGET_DIR):
        print(f"📂 Creating folder: {TARGET_DIR}")
        os.makedirs(TARGET_DIR, exist_ok=True)
    os.chdir(TARGET_DIR)

    print(f"🚀 Using aria2c to download resources to {TARGET_DIR}...\n")

    for name, url in RESOURCES:
        if os.path.exists(name):
            print(f"✅ {name} already exists. Skipping.")
            continue
        
        print(f"📥 Downloading {name}...")
        
        # FIX: We add --no-proxy=true to bypass your environment variable error
        # -c: continue, -s16: connections, -x16: max connections per server
        cmd = [
            "aria2c", 
            "--no-proxy=true", 
            "-c", "-s", "16", "-x", "16", 
            "-o", name, 
            url
        ]
        
        # Execute the command
        subprocess.run(cmd)

    print("\n✅ All available books are now in your Witcher Library!")

if __name__ == "__main__":
    harvest()

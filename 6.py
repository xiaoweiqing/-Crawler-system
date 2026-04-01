import os
import subprocess

# Target folder
TARGET_DIR = os.path.expanduser("~/Documents/ASOIAF_Series")

# This is a public Archive.org identifier that allows direct downloads
BASE_URL = "https://archive.org/download/a-song-of-ice-and-fire-george-r.-r.-martin"

# The 5 original novels
RESOURCES = [
    ("1_A_Game_of_Thrones.pdf", f"{BASE_URL}/1%20A%20Game%20of%20Thrones.pdf"),
    ("2_A_Clash_of_Kings.pdf", f"{BASE_URL}/2%20A%20Clash%20of%20Kings.pdf"),
    ("3_A_Storm_of_Swords.pdf", f"{BASE_URL}/3%20A%20Storm%20of%20Swords.pdf"),
    ("4_A_Feast_for_Crows.pdf", f"{BASE_URL}/4%20A%20Feast%20for%20Crows.pdf"),
    ("5_A_Dance_with_Dragons.pdf", f"{BASE_URL}/5%20A%20Dance%20with%20Dragons.pdf")
]

def download_got():
    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR, exist_ok=True)
    os.chdir(TARGET_DIR)

    print(f"🚀 Downloading the Game of Thrones series to {TARGET_DIR}...")
    
    for name, url in RESOURCES:
        if os.path.exists(name):
            print(f"✅ {name} already exists.")
            continue
            
        print(f"📥 Downloading {name}...")
        # Using aria2c with the bypass fix for your Fedora environment
        cmd = ["aria2c", "--no-proxy=true", "-c", "-s", "16", "-x", "16", "-o", name, url]
        subprocess.run(cmd)

if __name__ == "__main__":
    download_got()
    print("\n📚 Done! You can now find the novels in your ASOIAF_Series folder.")

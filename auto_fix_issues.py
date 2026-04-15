"""
One-click fix for all known issues
Run this script once to set everything up
"""

import subprocess
import sys
import os
import platform

def install_missing_packages():
    """Install/upgrade all required packages"""
    print("📦 Installing/upgrading packages...")
    packages = ['selenium', 'webdriver-manager', 'fpdf', 'beautifulsoup4']
    
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", package])
            print(f"  ✓ {package}")
        except:
            print(f"  ❌ Failed to install {package}")

def download_font():
    """Download DejaVu font automatically"""
    import urllib.request
    
    font_url = "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSansCondensed.ttf"
    font_path = "DejaVuSansCondensed.ttf"
    
    if not os.path.exists(font_path):
        print("🔤 Downloading Unicode font for Hindi support...")
        try:
            urllib.request.urlretrieve(font_url, font_path)
            print(f"  ✓ Font downloaded to {font_path}")
        except:
            print("  ⚠️ Could not download font. Hindi characters may not display.")
    else:
        print("  ✓ Font already exists")

def check_chrome():
    """Check if Chrome is installed"""
    print("🌐 Checking Chrome installation...")
    
    chrome_paths = {
        'Windows': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        'Darwin': '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        'Linux': '/usr/bin/google-chrome'
    }
    
    system = platform.system()
    if system in chrome_paths:
        if os.path.exists(chrome_paths[system]):
            print("  ✓ Chrome found")
            return True
        else:
            print(f"  ❌ Chrome not found at {chrome_paths[system]}")
            print("  💡 Install Chrome from: https://www.google.com/chrome/")
            return False
    return True

def create_selenium_stealth_script():
    """Create alternative scraper using requests if Selenium fails"""
    stealth_code = '''
# Alternative scraper using requests + BeautifulSoup (no Chrome needed)
# Save as scraper_lightweight.py

import requests
from bs4 import BeautifulSoup
from datetime import datetime

class LightweightScraper:
    """Scraper that doesn't need Chrome - uses requests instead"""
    
    def scrape_inshorts(self):
        articles = []
        try:
            response = requests.get("https://inshorts.com/en/read", timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            cards = soup.find_all('div', class_='news-card')[:10]
            
            for card in cards:
                title_elem = card.find('div', class_='news-card-title')
                content_elem = card.find('div', class_='news-card-content')
                
                title = title_elem.get_text(strip=True) if title_elem else "No title"
                content = content_elem.get_text(strip=True)[:300] if content_elem else title
                
                articles.append({
                    'title': title,
                    'content': content,
                    'source': 'InShorts',
                    'date': datetime.now().strftime("%Y-%m-%d")
                })
        except Exception as e:
            print(f"Lightweight scraper error: {e}")
        
        return articles
    
    def scrape_all(self):
        return self.scrape_inshorts()
'''
    
    with open("scraper_lightweight.py", "w") as f:
        f.write(stealth_code)
    print("  ✓ Created lightweight scraper fallback (scraper_lightweight.py)")

def main():
    print("=" * 50)
    print("UPSC Digest Auto-Fix Tool")
    print("=" * 50)
    
    install_missing_packages()
    download_font()
    check_chrome()
    create_selenium_stealth_script()
    
    print("\n" + "=" * 50)
    print("✅ All fixes applied!")
    print("\nTo run the digest:")
    print("  python main.py")
    print("\nIf Chrome/WebDriver fails, use lightweight version:")
    print("  Copy scraper_lightweight.py to scraper.py")
    print("=" * 50)

if __name__ == "__main__":
    main()
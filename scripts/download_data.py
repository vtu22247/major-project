import requests
import pandas as pd
from pathlib import Path
import time
import json

def download_openphish():
    """Download OpenPhish community feed"""
    print("1. Downloading OpenPhish feed...")
    url = "https://openphish.com/feed.txt"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        urls = response.text.strip().split('\n')
        urls = [u.strip() for u in urls if u.strip() and u.startswith('http')]
        df = pd.DataFrame({'url': urls, 'label': 1, 'source': 'openphish'})
        
        print(f"   ✓ Downloaded {len(df)} phishing URLs from OpenPhish")
        return df
    except Exception as e:
        print(f"   ✗ Error downloading OpenPhish: {e}")
        return pd.DataFrame()

def download_phishtank():
    """Download PhishTank verified phishing URLs"""
    print("2. Downloading PhishTank feed...")
    url = "http://data.phishtank.com/data/online-valid.json"
    
    try:
        # Add headers and delay to avoid rate limiting
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        time.sleep(2)  # Add delay
        response = requests.get(url, timeout=60, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        urls = [item['url'] for item in data if 'url' in item]
        df = pd.DataFrame({'url': urls, 'label': 1, 'source': 'phishtank'})
        
        print(f"   ✓ Downloaded {len(df)} phishing URLs from PhishTank")
        return df
    except requests.exceptions.HTTPError as e:
        if "429" in str(e):
            print(f"   ⚠️ PhishTank rate limited - skipping (will use other sources)")
        else:
            print(f"   ✗ Error downloading PhishTank: {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"   ✗ Error downloading PhishTank: {e}")
        return pd.DataFrame()

def download_urlhaus():
    """Download URLhaus malware URLs"""
    print("3. Downloading URLhaus malware feed...")
    url = "https://urlhaus.abuse.ch/downloads/csv_recent/"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, timeout=30, headers=headers)
        response.raise_for_status()
        
        # Parse CSV (skip comment lines starting with #)
        lines = [line for line in response.text.split('\n') if line and not line.startswith('#')]
        
        if len(lines) > 1:
            from io import StringIO
            try:
                # Try different CSV parsing approaches
                df = pd.read_csv(StringIO('\n'.join(lines)), quoting=1, on_bad_lines='skip')
                
                # Check for different possible column names
                url_column = None
                for col in ['url', 'URL', 'malware_url', 'Malware_URL']:
                    if col in df.columns:
                        url_column = col
                        break
                
                if url_column:
                    urls = df[url_column].dropna().tolist()
                    # Filter valid URLs
                    urls = [u for u in urls if isinstance(u, str) and u.startswith('http')]
                    
                    if urls:
                        df = pd.DataFrame({'url': urls, 'label': 1, 'source': 'urlhaus'})
                        print(f"   ✓ Downloaded {len(df)} malware URLs from URLhaus")
                        return df
                
            except Exception as parse_error:
                print(f"   ⚠️ URLhaus CSV parsing failed: {parse_error}")
        
        print(f"   ⚠️ No valid URLs found in URLhaus feed")
        return pd.DataFrame()
    except Exception as e:
        print(f"   ✗ Error downloading URLhaus: {e}")
        return pd.DataFrame()

def download_benign_urls():
    """Download Tranco top domains as benign samples"""
    print("4. Downloading benign URLs from Tranco...")
    url = "https://tranco-list.eu/top-1m.csv.zip"
    
    try:
        df = pd.read_csv(url, compression='zip', header=None, names=['rank', 'domain'])
        # Take top 50000 domains for more data
        df = df.head(50000)
        df['url'] = 'https://' + df['domain']
        df['label'] = 0  # 0 = benign
        df['source'] = 'tranco'
        df = df[['url', 'label', 'source']]
        
        print(f"   ✓ Downloaded {len(df)} benign URLs from Tranco")
        return df
    except Exception as e:
        print(f"   ✗ Error downloading Tranco: {e}")
        return pd.DataFrame()

def download_alexa_benign():
    """Generate additional benign URLs from common domains"""
    print("5. Adding common benign domains...")
    
    common_domains = [
        'google.com', 'youtube.com', 'facebook.com', 'twitter.com', 'instagram.com',
        'linkedin.com', 'reddit.com', 'wikipedia.org', 'amazon.com', 'ebay.com',
        'netflix.com', 'microsoft.com', 'apple.com', 'github.com', 'stackoverflow.com',
        'medium.com', 'wordpress.com', 'blogger.com', 'tumblr.com', 'pinterest.com',
        'yahoo.com', 'bing.com', 'duckduckgo.com', 'baidu.com', 'yandex.com',
        'cnn.com', 'bbc.com', 'nytimes.com', 'theguardian.com', 'forbes.com',
        'espn.com', 'imdb.com', 'spotify.com', 'twitch.tv', 'discord.com',
        'zoom.us', 'dropbox.com', 'adobe.com', 'salesforce.com', 'oracle.com'
    ]
    
    # Generate variations
    urls = []
    for domain in common_domains:
        urls.append(f'https://{domain}')
        urls.append(f'https://www.{domain}')
        urls.append(f'https://{domain}/about')
        urls.append(f'https://{domain}/contact')
        urls.append(f'https://{domain}/help')
    
    df = pd.DataFrame({'url': urls, 'label': 0, 'source': 'common'})
    print(f"   ✓ Added {len(df)} common benign URLs")
    return df

def generate_synthetic_phishing():
    """Generate synthetic phishing URLs as backup"""
    print("6. Generating synthetic phishing URLs as backup...")
    
    # Common phishing patterns
    suspicious_domains = [
        'paypal-security.tk', 'amazon-verify.ml', 'microsoft-update.ga',
        'apple-id-locked.cf', 'google-security.gq', 'facebook-help.tk',
        'netflix-billing.ml', 'instagram-verify.ga', 'linkedin-security.cf',
        'twitter-suspended.gq', 'ebay-account.tk', 'walmart-winner.ml'
    ]
    
    suspicious_paths = [
        '/login', '/signin', '/verify', '/update', '/confirm', '/secure',
        '/account/suspended', '/billing/update', '/security/verify',
        '/winner/claim', '/urgent/action', '/locked/account'
    ]
    
    urls = []
    for domain in suspicious_domains:
        urls.append(f'http://{domain}')  # No HTTPS (suspicious)
        urls.append(f'https://{domain}')
        for path in suspicious_paths[:3]:  # Limit combinations
            urls.append(f'http://{domain}{path}')
    
    # Add IP-based URLs (highly suspicious)
    for i in range(10):
        ip = f"192.168.{i}.{i+1}"
        urls.append(f'http://{ip}/paypal/login')
        urls.append(f'http://{ip}/amazon/verify')
    
    df = pd.DataFrame({'url': urls, 'label': 1, 'source': 'synthetic'})
    print(f"   ✓ Generated {len(df)} synthetic phishing URLs")
    return df

def main():
    print("=" * 70)
    print("ENHANCED PHISHING DATASET DOWNLOADER")
    print("=" * 70)
    print(f"Started at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Create directories
    Path('data/raw').mkdir(parents=True, exist_ok=True)
    Path('data/processed').mkdir(parents=True, exist_ok=True)
    Path('models').mkdir(parents=True, exist_ok=True)
    Path('data/archive').mkdir(parents=True, exist_ok=True)
    
    # Archive old dataset if exists
    old_dataset = Path('data/raw/urls.csv')
    if old_dataset.exists():
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        archive_path = f'data/archive/urls_{timestamp}.csv'
        old_dataset.rename(archive_path)
        print(f"📦 Archived old dataset to {archive_path}\n")
    
    print("Downloading from multiple sources...\n")
    
    # Download all phishing sources
    phishing_dfs = []
    
    openphish_df = download_openphish()
    if not openphish_df.empty:
        phishing_dfs.append(openphish_df)
    
    phishtank_df = download_phishtank()
    if not phishtank_df.empty:
        phishing_dfs.append(phishtank_df)
    
    urlhaus_df = download_urlhaus()
    if not urlhaus_df.empty:
        phishing_dfs.append(urlhaus_df)
    
    # Add synthetic phishing URLs as backup
    synthetic_df = generate_synthetic_phishing()
    if not synthetic_df.empty:
        phishing_dfs.append(synthetic_df)
    
    # Download benign sources
    benign_dfs = []
    
    tranco_df = download_benign_urls()
    if not tranco_df.empty:
        benign_dfs.append(tranco_df)
    
    common_df = download_alexa_benign()
    if not common_df.empty:
        benign_dfs.append(common_df)
    
    print("\n" + "=" * 70)
    print("COMBINING AND BALANCING DATASET")
    print("=" * 70)
    
    # Combine all phishing URLs
    if phishing_dfs:
        phishing_combined = pd.concat(phishing_dfs, ignore_index=True)
        # Remove duplicates
        phishing_combined = phishing_combined.drop_duplicates(subset=['url'])
        print(f"✓ Total phishing URLs: {len(phishing_combined)}")
    else:
        print("✗ No phishing URLs downloaded!")
        return
    
    # Combine all benign URLs
    if benign_dfs:
        benign_combined = pd.concat(benign_dfs, ignore_index=True)
        # Remove duplicates
        benign_combined = benign_combined.drop_duplicates(subset=['url'])
        print(f"✓ Total benign URLs: {len(benign_combined)}")
    else:
        print("✗ No benign URLs downloaded!")
        return
    
    # Balance dataset (use minimum size or cap at reasonable limit)
    max_per_class = 50000  # Maximum URLs per class
    min_size = min(len(phishing_combined), len(benign_combined), max_per_class)
    
    print(f"\n📊 Balancing dataset to {min_size} URLs per class...")
    
    phishing_balanced = phishing_combined.sample(n=min_size, random_state=42)
    benign_balanced = benign_combined.sample(n=min_size, random_state=42)
    
    # Combine and shuffle
    combined_df = pd.concat([phishing_balanced, benign_balanced], ignore_index=True)
    combined_df = combined_df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save
    output_path = 'data/raw/urls.csv'
    combined_df.to_csv(output_path, index=False)
    
    # Save metadata
    metadata = {
        'download_date': time.strftime('%Y-%m-%d %H:%M:%S'),
        'total_urls': len(combined_df),
        'phishing_urls': int((combined_df['label']==1).sum()),
        'benign_urls': int((combined_df['label']==0).sum()),
        'sources': combined_df['source'].value_counts().to_dict()
    }
    
    with open('data/raw/metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print("\n" + "=" * 70)
    print("✅ DATASET DOWNLOAD COMPLETE!")
    print("=" * 70)
    print(f"📁 Saved to: {output_path}")
    print(f"📊 Total URLs: {len(combined_df):,}")
    print(f"🚨 Phishing: {metadata['phishing_urls']:,}")
    print(f"✅ Benign: {metadata['benign_urls']:,}")
    print(f"\n📈 Sources breakdown:")
    for source, count in metadata['sources'].items():
        print(f"   - {source}: {count:,}")
    print(f"\n⏰ Completed at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

if __name__ == '__main__':
    main()

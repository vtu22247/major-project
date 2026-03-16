import tldextract
import Levenshtein
import re

class BrandDetector:
    """Detect brand impersonation and lookalike domains"""
    
    def __init__(self):
        # Top brands to protect (expand this list)
        self.brands = {
            'paypal': 'paypal.com',
            'amazon': 'amazon.com',
            'microsoft': 'microsoft.com',
            'apple': 'apple.com',
            'google': 'google.com',
            'facebook': 'facebook.com',
            'instagram': 'instagram.com',
            'netflix': 'netflix.com',
            'linkedin': 'linkedin.com',
            'twitter': 'twitter.com',
            'ebay': 'ebay.com',
            'walmart': 'walmart.com',
            'chase': 'chase.com',
            'bankofamerica': 'bankofamerica.com',
            'wellsfargo': 'wellsfargo.com',
            'citibank': 'citibank.com',
            'usbank': 'usbank.com',
            'americanexpress': 'americanexpress.com',
            'discover': 'discover.com',
            'capitalone': 'capitalone.com'
        }
        
        # Common homoglyphs
        self.homoglyphs = {
            'a': ['а', 'ɑ', 'α'],  # Cyrillic/Greek a
            'e': ['е', 'ε'],        # Cyrillic/Greek e
            'o': ['о', 'ο', '0'],   # Cyrillic/Greek o, zero
            'p': ['р', 'ρ'],        # Cyrillic/Greek p
            'c': ['с', 'ϲ'],        # Cyrillic/Greek c
            'i': ['і', 'ι', '1', 'l'],  # Cyrillic/Greek i, one, L
            'l': ['ӏ', '1', 'i'],   # Cyrillic l, one, i
        }
    
    def check_url(self, url):
        """Check if URL impersonates a known brand"""
        extracted = tldextract.extract(url)
        domain = extracted.domain.lower()
        full_domain = f"{extracted.domain}.{extracted.suffix}".lower()
        subdomain = extracted.subdomain.lower()
        
        result = {
            'is_suspicious': False,
            'matched_brand': None,
            'similarity': 0.0,
            'reason': ''
        }
        
        # Check each brand
        for brand_name, legitimate_domain in self.brands.items():
            # Exact match - legitimate
            if full_domain == legitimate_domain:
                continue
            
            # Brand in subdomain (e.g., paypal.fake-site.com)
            if brand_name in subdomain:
                result['is_suspicious'] = True
                result['matched_brand'] = brand_name
                result['similarity'] = 1.0
                result['reason'] = f"Brand '{brand_name}' found in subdomain"
                return result
            
            # Levenshtein distance check
            distance = Levenshtein.distance(domain, brand_name)
            similarity = 1 - (distance / max(len(domain), len(brand_name)))
            
            if similarity > 0.8 and domain != brand_name:  # High similarity but not exact
                result['is_suspicious'] = True
                result['matched_brand'] = brand_name
                result['similarity'] = similarity
                result['reason'] = f"Domain very similar to '{brand_name}' (typosquatting)"
                return result
            
            # Check for brand with extra characters
            if brand_name in domain and domain != brand_name:
                result['is_suspicious'] = True
                result['matched_brand'] = brand_name
                result['similarity'] = 0.9
                result['reason'] = f"Domain contains '{brand_name}' with extra characters"
                return result
            
            # Homoglyph detection
            if self._has_homoglyphs(domain, brand_name):
                result['is_suspicious'] = True
                result['matched_brand'] = brand_name
                result['similarity'] = 0.95
                result['reason'] = f"Domain uses lookalike characters to mimic '{brand_name}'"
                return result
        
        return result
    
    def _has_homoglyphs(self, domain, brand):
        """Check if domain uses homoglyphs to mimic brand"""
        # Simple check: if domain length matches and has non-ASCII chars
        if len(domain) == len(brand):
            # Check for non-ASCII characters
            if any(ord(c) > 127 for c in domain):
                # Check if ASCII version is similar to brand
                ascii_domain = ''.join(c if ord(c) < 128 else '?' for c in domain)
                if Levenshtein.distance(ascii_domain, brand) <= 2:
                    return True
        return False

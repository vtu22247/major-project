import re
import math
from urllib.parse import urlparse
import tldextract
from collections import Counter

class URLFeatureExtractor:
    """Extract lexical features from URLs"""
    
    def __init__(self):
        self.suspicious_keywords = [
            'login', 'signin', 'account', 'verify', 'secure', 'update',
            'confirm', 'banking', 'paypal', 'amazon', 'apple', 'microsoft',
            'password', 'suspend', 'locked', 'unusual', 'click', 'urgent'
        ]
        
        self.suspicious_tlds = [
            'tk', 'ml', 'ga', 'cf', 'gq', 'xyz', 'top', 'work', 'click'
        ]
    
    def extract_single(self, url):
        """Extract features from a single URL"""
        try:
            parsed = urlparse(url)
            extracted = tldextract.extract(url)
            
            features = {}
            
            # Basic length features
            features['url_length'] = len(url)
            features['hostname_length'] = len(parsed.netloc)
            features['path_length'] = len(parsed.path)
            features['query_length'] = len(parsed.query)
            
            # Domain features
            features['subdomain_count'] = len(extracted.subdomain.split('.')) if extracted.subdomain else 0
            features['domain_length'] = len(extracted.domain)
            features['tld_length'] = len(extracted.suffix)
            
            # Path features
            features['path_depth'] = len([p for p in parsed.path.split('/') if p])
            features['num_params'] = len(parsed.query.split('&')) if parsed.query else 0
            
            # Character distribution
            features['digit_count'] = sum(c.isdigit() for c in url)
            features['digit_ratio'] = features['digit_count'] / len(url) if len(url) > 0 else 0
            features['letter_count'] = sum(c.isalpha() for c in url)
            features['letter_ratio'] = features['letter_count'] / len(url) if len(url) > 0 else 0
            
            # Special characters
            features['special_char_count'] = len(re.findall(r'[^a-zA-Z0-9]', url))
            features['dot_count'] = url.count('.')
            features['dash_count'] = url.count('-')
            features['underscore_count'] = url.count('_')
            features['at_count'] = url.count('@')
            features['slash_count'] = url.count('/')
            features['question_count'] = url.count('?')
            features['equals_count'] = url.count('=')
            features['ampersand_count'] = url.count('&')
            
            # Entropy
            features['entropy'] = self._calculate_entropy(url)
            features['domain_entropy'] = self._calculate_entropy(extracted.domain)
            
            # Suspicious indicators
            features['has_ip'] = 1 if self._has_ip(parsed.netloc) else 0
            features['has_port'] = 1 if ':' in parsed.netloc and not parsed.netloc.startswith('[') else 0
            features['suspicious_tld'] = 1 if extracted.suffix in self.suspicious_tlds else 0
            features['suspicious_keywords'] = sum(1 for kw in self.suspicious_keywords if kw in url.lower())
            
            # Protocol
            features['is_https'] = 1 if parsed.scheme == 'https' else 0
            
            # Token features
            tokens = re.findall(r'\w+', url.lower())
            features['token_count'] = len(tokens)
            features['avg_token_length'] = sum(len(t) for t in tokens) / len(tokens) if tokens else 0
            features['max_token_length'] = max(len(t) for t in tokens) if tokens else 0
            
            # Consecutive characters
            features['max_consecutive_digits'] = self._max_consecutive(url, str.isdigit)
            features['max_consecutive_letters'] = self._max_consecutive(url, str.isalpha)
            
            return features
            
        except Exception as e:
            print(f"Error extracting features from {url}: {e}")
            return self._get_default_features()
    
    def extract_batch(self, urls):
        """Extract features from multiple URLs"""
        return [self.extract_single(url) for url in urls]
    
    def _calculate_entropy(self, text):
        """Calculate Shannon entropy"""
        if not text:
            return 0
        counter = Counter(text)
        length = len(text)
        entropy = -sum((count/length) * math.log2(count/length) for count in counter.values())
        return entropy
    
    def _has_ip(self, netloc):
        """Check if netloc contains IP address"""
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        return bool(re.search(ip_pattern, netloc))
    
    def _max_consecutive(self, text, condition):
        """Find maximum consecutive characters matching condition"""
        max_count = 0
        current_count = 0
        for char in text:
            if condition(char):
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 0
        return max_count
    
    def _get_default_features(self):
        """Return default features for error cases"""
        return {f: 0 for f in [
            'url_length', 'hostname_length', 'path_length', 'query_length',
            'subdomain_count', 'domain_length', 'tld_length', 'path_depth',
            'num_params', 'digit_count', 'digit_ratio', 'letter_count',
            'letter_ratio', 'special_char_count', 'dot_count', 'dash_count',
            'underscore_count', 'at_count', 'slash_count', 'question_count',
            'equals_count', 'ampersand_count', 'entropy', 'domain_entropy',
            'has_ip', 'has_port', 'suspicious_tld', 'suspicious_keywords',
            'is_https', 'token_count', 'avg_token_length', 'max_token_length',
            'max_consecutive_digits', 'max_consecutive_letters'
        ]}

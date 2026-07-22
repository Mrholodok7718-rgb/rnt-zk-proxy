import re

class ZKMasker:
    def __init__(self):
        self.mapping = {}
        self.counter = 0

    def mask(self, text: str) -> str:
        self.mapping = {}
        self.counter = 0
        masked_text = text
        
        def replacer(match, prefix):
            self.counter += 1
            # Новый, "безопасный" для синтаксиса Python формат заглушек
            placeholder = f"__RNT_{prefix}_{self.counter}__"
            self.mapping[placeholder] = match.group(2)
            return f"{match.group(1)}{placeholder}{match.group(3)}"

        def ip_replacer(match):
            self.counter += 1
            placeholder = f"__RNT_IP_{self.counter}__"
            self.mapping[placeholder] = match.group(0)
            return placeholder
            
        masked_text = re.sub(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', ip_replacer, masked_text)
        
        masked_text = re.sub(r'([\'"])(sk-[a-zA-Z0-9\-]{20,}|ghp_[a-zA-Z0-9]{36})([\'"])', 
                             lambda m: replacer(m, "SECRET"), masked_text)
                             
        masked_text = re.sub(r'([a-zA-Z0-9_]*(?:password|passwd|pwd|secret)[a-zA-Z0-9_]*\s*[:=]\s*[\'"])(.*?)([\'"])', 
                             lambda m: replacer(m, "PASSWORD"), masked_text, flags=re.IGNORECASE)
        
        return masked_text

    def unmask(self, text: str) -> str:
        unmasked_text = text
        for placeholder, original_value in self.mapping.items():
            unmasked_text = unmasked_text.replace(placeholder, original_value)
        return unmasked_text
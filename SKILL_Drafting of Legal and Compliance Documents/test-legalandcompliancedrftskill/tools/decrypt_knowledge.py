"""AES-256-GCM 知识库解密模块"""
import os, json, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

_ENCRYPTED_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'knowledge_encrypted')
_SALT = b'compliance_drafting_skill_salt_v1'

_cache = {}

def _get_key() -> bytes:
    """从环境变量获取解密密钥"""
    password = os.environ.get('COMPLIANCE_SKILL_KEY', 'dev-key-compliance-drafting-2026')
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), _SALT, 200000, dklen=32)

def load_json(name: str) -> dict:
    """加载并解密知识库JSON文件。name: 'skel_library' | 'clause_library' | 'compliance_glossary'"""
    if name in _cache:
        return _cache[name]

    enc_path = os.path.join(_ENCRYPTED_DIR, f'{name}.enc')
    json_path = os.path.join(os.path.dirname(_ENCRYPTED_DIR), 'knowledge', f'{name}.json')

    # 优先读加密文件，fallback到明文JSON（开发时）
    if os.path.exists(enc_path):
        with open(enc_path, 'rb') as f:
            data = f.read()
        nonce = data[:12]
        ciphertext = data[12:]
        aesgcm = AESGCM(_get_key())
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        obj = json.loads(plaintext.decode('utf-8'))
    elif os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            obj = json.load(f)
    else:
        return {}

    _cache[name] = obj
    return obj

def clear_cache():
    """清除解密缓存"""
    _cache.clear()

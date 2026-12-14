"""Password-encrypt the AI Dan site into one static HTML page.

Usage: AIDAN_PW='your passphrase' python3 encrypt.py <site.html> <out.html>

The whole page (text, data, fonts, logo) is encrypted with AES-256-GCM. The key comes from the
password with PBKDF2-HMAC-SHA256 (600,000 iterations, random 16-byte salt). The output holds only
the salt, the nonce, the ciphertext and a small password form that decrypts in the browser
(Web Crypto). The password is read from the environment and is never written anywhere.
"""
import base64, os, re, sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 600_000
src, out = sys.argv[1:3]
pw = os.environ.get('AIDAN_PW')
if not pw:
    sys.exit('Set AIDAN_PW to the password.')
# Bundle the responsive layout before encryption so the page stays standalone.
root = Path(__file__).parent
html = Path(src).read_text(encoding='utf-8')
for tag, name, ext in [('style', 'head', 'css'), ('script', 'body', 'js')]:
    marker = f'</{name}>'
    content = (root / f'layout.{ext}').read_text(encoding='utf-8')
    addition = f'<{tag} id="responsive-{ext}">\n{content}\n</{tag}>\n'
    if f'id="responsive-{ext}"' in html:
        start = html.index(f'<{tag} id="responsive-{ext}">')
        html = html[:start] + html[html.index(f'</{tag}>', start) + len(tag) + 3:]
    before, end, after = html.rpartition(marker)
    if not end:
        sys.exit(f'Missing {marker} in source')
    html = before + addition + end + after
plain = html.encode('utf-8')
salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw.encode('utf-8'))
ct = AESGCM(key).encrypt(iv, plain, None)
b = lambda x: base64.b64encode(x).decode()

page = (root / 'login.html').read_text(encoding='utf-8')
# Share only the variable font with the public cover.
font = re.search(r'@font-face\{font-family:"Source Sans 3";font-style:normal;font-weight:200 900;src:url\(data:font/woff2;base64,[A-Za-z0-9+/=]+', html)
if not font:
    sys.exit("Expected the embedded Source Sans 3 variable font.")
page = page.replace('/* STUDY_FONT */', font.group() + ') format("woff2");font-display:swap}')
page = page.replace('__SALT__', b(salt)).replace('__IV__', b(iv)).replace('__CT__', b(ct)).replace('__ITER__', str(ITER))
open(out, 'w').write(page)
print(out, len(page), 'bytes')

"""Password-encrypt the AI Dan site into one static HTML page.

Usage: AIDAN_PW='your passphrase' python3 encrypt.py <site.html> <out.html>

The whole page (text, data, fonts, logo) is encrypted with AES-256-GCM. The key comes from the
password with PBKDF2-HMAC-SHA256 (600,000 iterations, random 16-byte salt). The output holds only
the salt, the nonce, the ciphertext and a small password form that decrypts in the browser
(Web Crypto). The password is read from the environment and is never written anywhere.
"""
import base64, os, sys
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

page = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>AI Dan: what we found</title>
<style>
:root{color-scheme:light dark}
body{margin:0;min-height:100vh;display:grid;place-items:center;font:18px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:light-dark(#fff,#0E1020);color:light-dark(#0E1020,#E9EBF5)}
form{box-sizing:border-box;width:min(400px,calc(100% - 40px));padding:28px;border:2px solid light-dark(#0E1020,#E9EBF5);border-radius:20px}
h1{font-size:26px;line-height:1.2;margin:0 0 6px;color:light-dark(#0028A5,#8FA6FF)}
p{margin:0 0 18px;color:light-dark(#474B5E,#B9BDD6);font-size:16px}
label{font-weight:700;font-size:15px;display:block;margin-bottom:6px}
input{box-sizing:border-box;width:100%;font:inherit;padding:12px 14px;border-radius:12px;border:2px solid light-dark(#DADDEB,#2C3154);background:transparent;color:inherit}
input:focus{outline:3px solid #F26B1D;outline-offset:1px}
button{margin-top:14px;width:100%;font-family:inherit;font-weight:700;font-size:17px;line-height:1;padding:14px;border:0;border-radius:30px;background:light-dark(#0028A5,#8FA6FF);color:light-dark(#fff,#0E1020);cursor:pointer}
#err{color:#C4281C;font-size:15px;margin:10px 0 0;min-height:1.4em}
</style></head><body>
<form id="f" autocomplete="off">
  <h1>AI Dan: what we found</h1>
  <p>AI and Society, UZH, Autumn Semester 2026. This page is password protected.</p>
  <label for="pw">Password</label>
  <input id="pw" type="password" autofocus required>
  <button type="submit" id="go">Open</button>
  <div id="err" role="alert"></div>
</form>
<script>
const S="__SALT__",I="__IV__",C="__CT__",N=__ITER__;
const u=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
document.getElementById('f').addEventListener('submit',async e=>{e.preventDefault();
  const go=document.getElementById('go'),err=document.getElementById('err');go.disabled=true;go.textContent='Opening…';err.textContent='';
  try{
    const base=await crypto.subtle.importKey('raw',new TextEncoder().encode(document.getElementById('pw').value),'PBKDF2',false,['deriveKey']);
    const key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:u(S),iterations:N,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt']);
    const html=new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:u(I)},key,u(C)));
    document.open();document.write(html);document.close();
  }catch(x){err.textContent='Wrong password. Please try again.';go.disabled=false;go.textContent='Open'}
});
</script>
</body></html>
'''
page = page.replace('__SALT__', b(salt)).replace('__IV__', b(iv)).replace('__CT__', b(ct)).replace('__ITER__', str(ITER))
open(out, 'w').write(page)
print(out, len(page), 'bytes')

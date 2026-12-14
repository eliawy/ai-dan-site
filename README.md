# AI Dan: what we found

Findings website of the AI Dan study (UZH, AI and Society, Autumn Semester 2026; Elia Wyrsch and Michael Ebling).

The site is **password protected**. `index.html` holds only encrypted data: the whole page (text, data, fonts, logo) is encrypted with AES-256-GCM, with the key derived from the password by PBKDF2-HMAC-SHA256 (600,000 iterations). The browser decrypts it locally after the password is entered; nothing is readable without it. Ask Elia for the password.

Live page: https://eliawy.github.io/ai-dan-site/

## Updating the page

```
AIDAN_PW='the password' python3 encrypt.py <unencrypted site.html> index.html
```

The unencrypted site is never committed here. `encrypt.py` needs the Python `cryptography` package.

Keep `layout.css` and `layout.js` next to `encrypt.py`. The build embeds them
before encryption, so the published page remains self-contained. Rebuild
`index.html` after changing either file. Keep the editable study HTML outside
this public repository.

The public cover lives in `login.html`. It is a build template. Edit it there and rebuild to update the password screen. Keep study data out of the template.

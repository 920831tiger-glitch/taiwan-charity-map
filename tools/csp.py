# Add a Content-Security-Policy and referrer policy to the repo's index.html.
# The inline <script> is allowed by its sha256 hash, so injected scripts cannot run.
import base64, hashlib, re, sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
hashes = []
for m in re.finditer(r'<script>(.*?)</script>', s, re.S):
    hashes.append("'sha256-" + base64.b64encode(hashlib.sha256(m.group(1).encode()).digest()).decode() + "'")
csp = ("default-src 'self'; script-src 'self' https://static.cloudflareinsights.com " + ' '.join(hashes) +
       "; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "img-src 'self' data:; connect-src 'self' https://api.twislandgood.org https://cloudflareinsights.com; object-src 'none'; base-uri 'self'; form-action 'none'")
tag = f'<meta http-equiv="Content-Security-Policy" content="{csp}">\n<meta name="referrer" content="strict-origin-when-cross-origin">'
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n<meta name="referrer"[^>]*>\n', '', s)
s = s.replace('<meta name="viewport"', tag + '\n<meta name="viewport"', 1)
BEACON = '<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "6d94d6ad04ec4279b04513b9605f6251"}\'></script>'
if 'cloudflareinsights.com/beacon' not in s:
    s = s.replace('</body>', BEACON + '\n</body>', 1)  # Cloudflare Web Analytics (no cookies), repo copy only
open(p, 'w', encoding='utf-8').write(s)
print(len(hashes), 'inline script(s) hashed')

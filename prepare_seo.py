#!/usr/bin/env python3
"""Usage: python tools/prepare_seo.py https://username.github.io/repo/ [directory]"""
import sys, re, json, html
from pathlib import Path
from urllib.parse import urlsplit, urljoin
from xml.etree.ElementTree import Element, SubElement, ElementTree, register_namespace
if len(sys.argv)<2: raise SystemExit(__doc__)
base=sys.argv[1].rstrip('/')+'/'
u=urlsplit(base)
if u.scheme!='https' or not u.netloc or u.query or u.fragment or u.username: raise SystemExit('Specify an actual HTTPS site base URL, without query or fragment.')
root=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parents[1]
ns='http://www.sitemaps.org/schemas/sitemap/0.9';register_namespace('',ns); tree=Element('{'+ns+'}urlset')
for f in sorted(root.glob('*.html')):
    url=urljoin(base,'' if f.name=='index.html' else f.name)
    t=f.read_text(encoding='utf-8'); meta=f'<link rel="canonical" href="{html.escape(url,quote=True)}"><meta property="og:url" content="{html.escape(url,quote=True)}">'
    t=re.sub(r'<!-- SEO_URLS -->(?:<link rel="canonical" href="[^"]*"><meta property="og:url" content="[^"]*">)?','<!-- SEO_URLS -->'+meta,t)
    def schema(m):
        data=json.loads(m.group(1));data['url']=url;data['isPartOf']['url']=base;return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False)+'</script>'
    t=re.sub(r'<script type="application/ld\+json">(.*?)</script>',schema,t,flags=re.S); f.write_text(t,encoding='utf-8')
    SubElement(SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text=url
ElementTree(tree).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
# robots.txt is authoritative only at origin root, not project subdirectories.
(root/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+urljoin(base,'sitemap.xml')+'\n',encoding='utf-8')
print('SEO prepared:',base)

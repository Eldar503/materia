"""Generate self-contained language routes. No online translation services."""
from pathlib import Path
from html import escape,unescape
from html.parser import HTMLParser
import json, hashlib, re
from translations import TEXT
from extras import EXTRA,MATERIALS

LEXICON={**TEXT,**EXTRA}
LANG={'ru':('Русский','RU','Язык','ru_RU'),'kk':('Қазақша','ҚАЗ','Тіл','kk_KZ'),'en':('English','EN','Language','en_US')}
def folder(lang):return '' if lang=='ru' else lang+'/'
def url(origin,lang,name):return origin+folder(lang)+('' if name=='index.html' else name)
def translate(text,lang):
    if lang=='ru' or not re.search('[А-Яа-яЁё]',text):return text
    key=' '.join(text.split())
    if key not in LEXICON:raise KeyError('Missing translation for '+repr(key))
    return text[:len(text)-len(text.lstrip())]+LEXICON[key][list(LANG).index(lang)-1]+text[len(text.rstrip()):]
def localized(obj,lang):
    if isinstance(obj,(list,tuple)):return [localized(entry,lang) for entry in obj]
    if isinstance(obj,dict):return {k:localized(v,lang) for k,v in obj.items()}
    return translate(obj,lang)
def version(p):return hashlib.sha256(p.read_bytes()).hexdigest()[:10]
def packed(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def json_config(root,out,data):
    for lang in LANG:
        dest=out/folder(lang)
        dest.mkdir(exist_ok=True)
        values=localized(data,lang)
        if lang!='ru':(dest/'content.json').write_text(json.dumps(values,ensure_ascii=False,indent=2)+'\n')
        (dest/'config.js').write_text("""(()=>{
const {base,local}=document.body.dataset,language=document.documentElement.lang;
const data=window.MATERIA_LIVE||"""+packed(values)+""";
const materials="""+packed(localized(MATERIALS,lang))+""";
window.MATERIA={...data,base,local,language,materials,endpoint:window.MATERIA_SERVER?base+'api/leads':''};
})();""")
def language_menu(lang,name,prefix,origin):
    items=''
    for l,(label,short,_,_) in LANG.items():
        current=' aria-current="page"' if l==lang else ''
        target=prefix+folder(l)+name if name!='404.html' else url(origin,l,'index.html')
        items+=f'<a href="{target}" hreflang="{l}" lang="{l}" aria-label="{label}"{current}>{label}</a>'
    return f'''<details class="languages"><summary aria-label="{LANG[lang][2]} · {LANG[lang][0]}">{LANG[lang][1]}<svg width="10" height="6" viewBox="0 0 10 6" fill="none" aria-hidden="true"><path d="M1 1L5 5L9 1" stroke="currentColor" stroke-width="1.4"/></svg></summary><div>{items}</div></details>'''

class LocalHTML(HTMLParser):
    def __init__(self,src,lang,name,origin,dest):
        super().__init__(convert_charrefs=True)
        self.lang=lang
        self.origin=origin
        self.name=name
        self.dest=dest
        self.tokens=[]
        self.prefix='../'*name.count('/')+('../' if lang!='ru' else '')
        self.local='../'*name.count('/')
        self.feed(src)
        self.close()
    def handle_decl(self,value):self.tokens.append('<!'+value+'>')
    def handle_comment(self,value):
        if value=='languages':self.tokens.append(language_menu(self.lang,self.name,self.prefix,self.origin))
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
    def handle_starttag(self,tag,attrs):
        html=self.get_starttag_text()
        d=dict(attrs)
        def replace(m):
            key,value=m.group(1),unescape(m.group(2))
            if key in ('alt','aria-label','aria-roledescription','title','data-item') or (key=='content' and (d.get('name')=='description' or d.get('property') in ('og:title','og:description'))):
                value='Интерьерлер' if key=='aria-label' and value=='Интерьеры' and self.lang=='kk' else translate(value,self.lang)
            elif key=='lang':value=self.lang
            elif key=='data-base':value=self.prefix
            elif key=='content' and d.get('property')=='og:url':value=url(self.origin,self.lang,self.name)
            elif key=='href' and d.get('rel')=='canonical':value=url(self.origin,self.lang,self.name)
            elif key in ('href','src') and not value.startswith(('#','https://')):
                v=value.removeprefix(self.local)
                fn=v.split('?')[0]
                if fn in ('app.js','config.js'):
                    value=self.local+fn+'?v='+version(self.dest/fn)
                elif fn=='api/runtime.js':
                    value=self.prefix+fn+'?lang='+self.lang
                elif fn.startswith('assets/') or fn in ('style.css','quote.css','quote.js'):value=self.prefix+v
            else:return m.group(0)
            return key+'="'+escape(value,quote=True)+'"'
        self.tokens.append(re.sub(r'(?<![\w-])([a-z-]+)="([^"]*)"',replace,html))
        if tag=='head' and self.name=='404.html':self.tokens.append(f'<base href="{self.origin+folder(self.lang)}">')
    def handle_endtag(self,tag):self.tokens.append('</'+tag+'>')
    def handle_data(self,text):self.tokens.append(escape(translate(text,self.lang),quote=False))
def localized_pages(root,out,data,pages,origin):
    entries=[]
    for lang in LANG:
        dest=out/folder(lang)
        src=(out/'app.js').read_text()
        if lang!='ru':
            def token(m):
                value=m.group(1)
                return packed(translate(value,lang)) if re.search('[А-Яа-яЁё]',value) else m.group(0)
            (dest/'app.js').write_text(re.sub(r"'([^'\n]*)'",token,src))
    for file in pages:
        original=(out/file).read_text()
        hide=file in ('404.html','thanks.html','project.html','item.html')
        alternates=''.join(f'<link rel="alternate" hreflang="{l}" href="{url(origin,l,file)}">' for l in LANG)+f'<link rel="alternate" hreflang="x-default" href="{url(origin,"ru",file)}">'
        for lang in LANG:
            dest=out/folder(lang)
            markup=''.join(LocalHTML(original,lang,file,origin,dest).tokens)
            canonical=url(origin,lang,file)
            meta=f'<meta property="og:locale" content="{LANG[lang][3]}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="MATERIA"><meta name="twitter:card" content="summary_large_image">'
            if hide:meta+='<meta name="robots" content="noindex, follow">'
            else:entries.append(canonical)
            org={"@context":"https://schema.org","@type":"Organization","@id":origin+'#organization',"name":"MATERIA","url":origin,"logo":origin+"assets/icon.svg","areaServed":["KZ","KG"]}
            meta+='<script type="application/ld+json">'+packed(org)+'</script>'
            markup=markup.replace('</head>',alternates+meta+'</head>')
            path=dest/file
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_text(markup)
    (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join('<url><loc>'+escape(elt)+'</loc></url>' for elt in entries)+'\n</urlset>\n')

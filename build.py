"""Build Texte_zum_Kopieren.html from Beschreibung_DE.md and Description_EN.md.
Usage: python build.py <folder>"""
import re,html,sys,pathlib
F=pathlib.Path(sys.argv[1])
def inl(s): return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',html.escape(s,quote=False))
def conv(md):
    out=[];L=md.strip().splitlines();i=0
    while i<len(L):
        l=L[i]
        if l.startswith('## '): out.append(f'<h2>{inl(l[3:])}</h2>');i+=1
        elif re.match(r'(- |\d+\. )',l):
            tag='ul' if l[0]=='-' else 'ol';it=[]
            while i<len(L) and re.match(r'(- |\d+\. )',L[i]): it.append('<li>'+inl(re.sub(r'^(- |\d+\. )','',L[i]))+'</li>');i+=1
            out.append(f'<{tag}>'+''.join(it)+f'</{tag}>')
        elif l.startswith('|'): # tables become lists: they survive every editor
            R=[]
            while i<len(L) and L[i].startswith('|'): R.append([c.strip() for c in L[i].strip('|').split('|')]);i+=1
            h,rows=R[0],R[2:]
            it=[f'<strong>{inl(r[0])}</strong>: '+', '.join(f'{inl(x)} {inl(y)}' for x,y in zip(h[1:],r[1:])) for r in rows]
            out.append('<ul>'+''.join(f'<li>{x}</li>' for x in it)+'</ul>')
        elif l.strip(): out.append(f'<p>{inl(l)}</p>');i+=1
        else: i+=1
    return '\n'.join(out)
def ptags(g): # Printables: space separated, one plain word per tag
    g=g.lower()
    for x,y in zip('äöüß',('ae','oe','ue','ss')): g=g.replace(x,y)
    return ' '.join(re.sub('[^a-z0-9]','',t) for t in g.split(','))
D={}
err=[]
for k,f in (('de','Beschreibung_DE.md'),('en','Description_EN.md')):
    s=(F/f).read_text(encoding='utf-8')
    if '\n---\n' not in s: sys.exit(f'{f}: line --- between head and body is missing')
    head,body=s.split('\n---\n',1)
    t=re.findall(r'^# (.+)',head,re.M); u=re.findall(r'\*\*(?:Kurzbeschreibung|Summary):\*\* (.+)',head); g=re.findall(r'\*\*Tags:\*\* (.+)',head)
    if not (len(t)==len(u)==len(g)==1): sys.exit(f'{f}: need one title, one summary and one tags line')
    if len(t[0])>50: err.append(f'{f}: title has {len(t[0])} characters, max 50')
    if len(u[0])>=120: err.append(f'{f}: summary has {len(u[0])} characters, must be under 120')
    if len(g[0].split(','))>10: err.append(f'{f}: more than 10 tags')
    if max(len(x.strip()) for x in g[0].split(','))>100: err.append(f'{f}: a tag is over 100 characters')
    if 'TODO' in s: err.append(f'{f}: TODO left in text')
    D[k]=dict(t=t[0],s=u[0],g=g[0],b=conv(body))
shape=lambda x:re.findall('<(h2|ul|ol|li|p)>',x)
if shape(D['de']['b'])!=shape(D['en']['b']): err.append('German and English differ in structure')
if err: sys.exit('\n'.join(err))
EXCL={'de':'''<details><summary>MakerWorld Exklusiv: vor dem Upload auf mehreren Seiten lesen</summary>
<p><strong>Exklusiv und gleichzeitig auf Printables oder anderen Seiten geht nicht.</strong> Der Vertrag nennt keine Ausnahme für andere Plattformen.</p>
<ul>
<li><strong>Exclusive Model:</strong> mindestens 90 Tage, läuft danach weiter, bis du selbst austrittst. War das Modell schon woanders online, muss es dort vorher gelöscht sein.</li>
<li><strong>14-Day Exclusive Launch:</strong> nur für Erstveröffentlichungen, endet nach 14 Tagen von selbst. Ab Tag 15 darfst du es auch woanders hochladen, wenn du nicht ins Exclusive-Model-Programm wechselst.</li>
<li><strong>Nicht exklusiv:</strong> jederzeit auf allen Seiten erlaubt.</li>
<li><strong>Voraussetzungen:</strong> mindestens 100 Drucke auf MakerWorld, volljährig, eigenes Druckprofil, mindestens ein Foto vom echten Druck, Standard Digital File License oder MakerWorld Exclusive License.</li>
<li><strong>Ausgeschlossen:</strong> ganz oder teilweise mit KI erzeugte Modelle, Remixe mit wenig Änderung, V2 eines schon teilnehmenden Modells, flache oder einfache Modelle (z. B. Schlüsselanhänger, Untersetzer, Magnete, Lithophanien, Testmodelle), viele MakerLab-Modelle.</li>
<li><strong>Bei Verstoß:</strong> Exklusiv-Punkte weg, im Wiederholungsfall Sperre.</li>
</ul>
<p>Stand 25.12.2026, ohne Gewähr. Es gilt der <a href="https://makerworld.com/en/exclusive-model-policy">Vertrag</a>, dazu die <a href="https://wiki.bambulab.com/en/makerworld/tutorials/exclusive-model-guideline">Richtlinie</a>.</p></details>''',
'en':'''<details><summary>MakerWorld exclusive: read before you upload to several sites</summary>
<p><strong>You cannot have an exclusive model on Printables or any other site at the same time.</strong> The agreement names no exempt platform.</p>
<ul>
<li><strong>Exclusive Model:</strong> at least 90 days, then it continues until you exit yourself. If the model was online elsewhere, remove it there first.</li>
<li><strong>14-Day Exclusive Launch:</strong> first releases only, ends by itself after 14 days. From day 15 you may upload it elsewhere, unless you join the Exclusive Model program.</li>
<li><strong>Not exclusive:</strong> allowed on all sites at any time.</li>
<li><strong>Requirements:</strong> at least 100 prints on MakerWorld, legal age, your own print profile, at least one photo of the real print, Standard Digital File License or MakerWorld Exclusive License.</li>
<li><strong>Excluded:</strong> models generated in whole or in part with AI, remixes with few changes, a V2 of a model that already takes part, flat or simple models (e.g. keychains, coasters, magnets, lithophanes, test models), many MakerLab models.</li>
<li><strong>If you break the rules:</strong> you lose the exclusive points, and repeated cases can lead to a ban.</li>
</ul>
<p>As of 2026-12-25, without guarantee. The <a href="https://makerworld.com/en/exclusive-model-policy">agreement</a> applies, together with the <a href="https://wiki.bambulab.com/en/makerworld/tutorials/exclusive-model-guideline">guideline</a>.</p></details>'''}
UI={'de':dict(title='Upload-Texte für MakerWorld und Printables',intro='Sprache wählen, Feld kopieren, im Portal mit Strg+V einfügen. Überschriften, Listen und Fettdruck kommen mit.',
 t='Titel',s='Kurzbeschreibung (Printables: Summary)',p='Tags für Printables',m='Tags für MakerWorld',mh='Tag anklicken, bei MakerWorld einfügen, Enter drücken. Benutzte Tags werden grau.',
 b='Beschreibung',copy='Kopieren',rich='Formatiert kopieren',ok='Kopiert',fail='Markiert: Strg+C drücken'),
'en':dict(title='Upload texts for MakerWorld and Printables',intro='Choose a language, copy a field and paste it on the site with Ctrl+V. Headings, lists and bold text are kept.',
 t='Title',s='Summary',p='Tags for Printables',m='Tags for MakerWorld',mh='Click a tag, paste it on MakerWorld, press Enter. Used tags turn grey.',
 b='Description',copy='Copy',rich='Copy with formatting',ok='Copied',fail='Selected: press Ctrl+C')}
def sec(k):
    d=D[k]; u=UI[k]; r=EXCL[k]
    for i,(lab,v) in enumerate(((u['t'],d['t']),(u['s'],d['s']),(u['p'],ptags(d['g'])))):
        r+=f'<section><div class="h"><h2>{lab}</h2><button data-c="{k}{i}">{u["copy"]}</button></div><div class="box" id="{k}{i}">{html.escape(v,quote=False)}</div></section>'
    chips=''.join(f'<button class="tag" data-v="{html.escape(t.strip())}">{html.escape(t.strip())}</button>' for t in d['g'].split(','))
    r+=f'<section><h2>{u["m"]}</h2><p>{u["mh"]}</p><div class="tags">{chips}</div></section>'
    r+=f'<section><div class="h"><h2>{u["b"]}</h2><button data-c="{k}b" data-rich>{u["rich"]}</button></div><div class="box text" id="{k}b">{d["b"]}</div></section>'
    return f'<main id="{k}" lang="{k}" data-ok="{u["ok"]}" data-fail="{u["fail"]}" hidden><h1>{u["title"]}</h1><p>{u["intro"]}</p>{r}</main>'
page='''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Upload-Texte: MakerWorld und Printables</title>
<style>
body{font:16px/1.55 "Segoe UI",sans-serif;color:#1d252c;background:#eef1f4;margin:0}
nav,main{max-width:780px;margin:auto;padding:20px}[hidden]{display:none}
h1{font-size:26px;margin:0 0 8px}h2{font-size:15px;margin:0}main>p{margin:0 0 18px}
button{font:600 14px "Segoe UI",sans-serif;padding:9px 16px;border:1px solid #2f5673;border-radius:6px;background:#2f5673;color:#fff;cursor:pointer}
button:hover{background:#234257}button:focus-visible{outline:3px solid #e0a800;outline-offset:2px}
nav button[aria-pressed=false]{background:#fff;color:#2f5673}nav{display:flex;gap:8px;padding-bottom:0}
section{margin-bottom:22px}section>p{margin:4px 0 10px}.tags{display:flex;flex-wrap:wrap;gap:8px}.tag{background:#fff;color:#2f5673}.tag:hover{background:#dfe8ee}.tag.used{background:#d5dade;color:#56616a;border-color:#a9b3bb}.h{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px}
.box{background:#fff;border:1px solid #cfd7de;border-radius:6px;padding:12px 16px;overflow-wrap:anywhere}.text h2{font-size:19px;margin:22px 0 6px}
details{background:#fff;border:1px solid #cfd7de;border-radius:6px;padding:12px 16px;margin-bottom:22px}summary{cursor:pointer;font-weight:600}a{color:#2f5673}
</style></head><body>
<nav><button data-l="en">English</button><button data-l="de">Deutsch</button></nav>
'''+sec('en')+sec('de')+'''
<script>
const show=l=>{
  document.querySelectorAll('main').forEach(m=>m.hidden=m.id!==l);
  document.querySelectorAll('[data-l]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.l===l));
  document.documentElement.lang=l; document.title=document.querySelector('#'+l+' h1').textContent;
};
show(navigator.language.startsWith('de')?'de':'en');
document.addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b) return;
  if(b.dataset.l){
    show(b.dataset.l); return;
  }
  const v=b.dataset.v, el=v?b:document.getElementById(b.dataset.c), old=b.dataset.t||(b.dataset.t=b.textContent);
  // copy event instead of the clipboard API: works from file:// and keeps page styles out
  const h=ev=>{ev.preventDefault();ev.clipboardData.setData('text/plain',v||el.innerText);
    if('rich' in b.dataset) ev.clipboardData.setData('text/html',el.innerHTML)};
  document.addEventListener('copy',h,{once:true});
  const ok=document.execCommand('copy'); document.removeEventListener('copy',h);
  if(v&&ok){b.classList.add('used');return}
  if(!ok) getSelection().selectAllChildren(el);
  const m=b.closest('main').dataset; b.textContent=ok?m.ok:m.fail; setTimeout(()=>b.textContent=old,1800);
});
</script></body></html>'''
o=F/'Texte_zum_Kopieren.html'; o.write_text(page,encoding='utf-8'); print('OK',o)

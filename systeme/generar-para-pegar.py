import re
root='/home/user/Mi-web/'
css=open(root+'styles.css',encoding='utf-8').read()
html=open(root+'index.html',encoding='utf-8').read()

def split_blocks(s):
    out=[];i=0;n=len(s)
    while i<n:
        j=s.find('{',i)
        if j<0: break
        sel=s[i:j].strip();depth=1;k=j+1
        while depth and k<n:
            depth+= (s[k]=='{') - (s[k]=='}'); k+=1
        out.append((sel,s[j+1:k-1]));i=k
    return out

def pre(sel):
    parts=[]
    for p in [x.strip() for x in sel.split(',')]:
        if p in ('html',): continue
        if p in ('body',':root'): parts.append('#hw')
        elif p=='*': parts.append('#hw, #hw *, #hw *::before, #hw *::after')
        else: parts.append('#hw '+p)
    return ', '.join(parts)

def conv(s):
    res=[]
    for sel,body in split_blocks(s):
        if sel.startswith('@media'):
            res.append(sel+' {\n'+conv(body)+'\n}')
        else:
            ps=pre(sel)
            if ps: res.append(ps+' {'+body+'}')
    return '\n'.join(res)

css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
scoped=conv(css)

header=re.search(r'<header.*?</header>',html,re.S).group(0)
main=re.search(r'<main>.*?</main>',html,re.S).group(0)
footer=re.search(r'<footer.*?</footer>',html,re.S).group(0)
body=header+'\n'+main+'\n'+footer
body=body.replace('<img src="foto-dayami.webp"','<img data-slot="portada" src=""').replace('<img src="foto-dayami-2.jpg"','<img data-slot="sobre" src=""')
body=re.sub(r'\s*<!--.*?-->','',body,flags=re.S)

js='''(function(){
  /* 1) Pega aqui los links de tus fotos (los copias desde tu Administrador de archivos de systeme.io) */
  var FOTO_PORTADA = "";   /* foto de la portada (la del traje turquesa) */
  var FOTO_SOBRE_MI = "";  /* foto de "Sobre mi" (la de la agenda) */

  var root=document.getElementById('hw');
  var fotos={portada:FOTO_PORTADA,sobre:FOTO_SOBRE_MI};
  root.querySelectorAll('img[data-slot]').forEach(function(img){
    var u=fotos[img.getAttribute('data-slot')];
    if(u){img.src=u;}else{img.style.display='none';}
  });
  var toggle=root.querySelector('.nav-toggle'),menu=root.querySelector('#menu');
  toggle.addEventListener('click',function(){var o=menu.classList.toggle('open');toggle.setAttribute('aria-expanded',o);});
  menu.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){menu.classList.remove('open');toggle.setAttribute('aria-expanded',false);});});
  root.querySelector('#year').textContent=new Date().getFullYear();
})();'''

intro='''<!--
  WEB DE DAYAMI ALEA · lista para pegar en systeme.io
  Como usarla:
  1. En tu pagina de la seccion Web, agrega un bloque de "Codigo personalizado" (HTML/JS) y pega TODO este archivo.
  2. Sube tus 2 fotos al Administrador de archivos, copia sus links y pegalos en las 2 lineas FOTO_PORTADA y FOTO_SOBRE_MI de abajo.
  3. Guarda y publica.
-->
'''
out=intro+'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<style>\n@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:ital,wght@0,600;0,700;1,500&display=swap");\n'+scoped+'\n#hw{display:block;width:100%}\n#hw .site-header{position:relative}\n#hw p, #hw li{font-size:inherit}\n#hw img{border:0;max-width:100%}\n#hw h1, #hw h2, #hw h3{margin-top:0}\n</style>\n<div id="hw">\n'+body+'\n</div>\n<script>\n'+js+'\n</script>\n'
open(root+'systeme/dayamialea-web-para-pegar.html','w',encoding='utf-8').write(out)
print(len(out),'bytes')

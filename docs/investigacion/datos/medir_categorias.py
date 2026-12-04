import urllib.request, urllib.parse, re, html, json, time
H={"User-Agent":"Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=25).read().decode("utf-8","replace")
    except Exception: return ""
def total(node,k):
    u="https://www.amazon.com/s?i=digital-text&rh="+urllib.parse.quote(f"n:{node}")+"&k="+urllib.parse.quote(k)
    m=re.search(r'"totalResultCount":\s*(\d+)',get(u)); return int(m.group(1)) if m else None
def top(node):
    p=get(f"https://www.amazon.com/gp/bestsellers/digital-text/{node}")
    t=re.findall(r'<div class="_cDEzb_p13n-sc-css-line-clamp-1_1Fn1y">([^<]+)<',p) or re.findall(r'p13n-sc-css-line-clamp-[0-9][^"]*">([^<]+)<',p)
    sp=sum(1 for x in t if 'Spanish Edition' in x or re.search(r'[áéíóúñ¿¡]',x))
    return len(t), sp, [html.unescape(x)[:60] for x in t[:3]]
C=[("15249013011","Teen & Young Adult > Literature & Fiction > Coming of Age"),
("7006673011","Teen & Young Adult > Social Issues > Death"),
("15249043011","Teen & Young Adult > Literature & Fiction > Loners & Outcasts"),
("15249082011","Teen & Young Adult > Literature & Fiction > Social & Family Issues"),
("15249015011","Teen & Young Adult > Literature & Fiction > Geography & Cultures"),
("6361435011","Literature & Fiction > Genre Fiction > Coming of Age"),
("214873968011","Literature & Fiction > Genre Fiction > Death, Grief & Bereavement"),
("14530449011","Literature & Fiction > Small Town & Rural"),
("7588769011","Literature & Fiction > Foreign Language Fiction > Spanish"),
("6520254011","Literature & Fiction > Genre Fiction > Metaphysical")]
out=[]
for n,name in C:
    a=total(n,"novela"); b=total(n,"realismo mágico"); c=top(n)
    out.append({"nodo":n,"categoria":name,"resultados_novela":a,"resultados_realismo_magico":b,"top100_vistos":c[0],"top_en_espanol":c[1],"top3":c[2]})
    print(out[-1],flush=True); time.sleep(1.5)
json.dump({"fecha":"2026-12-04","fuente":"amazon.com Kindle: /s?i=digital-text&rh=n:<nodo>&k=<palabra> totalResultCount; /gp/bestsellers/digital-text/<nodo>","datos":out},open("datos/competencia-categorias.json","w"),ensure_ascii=False,indent=1)

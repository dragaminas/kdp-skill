import urllib.request, urllib.parse, re, json, time, html
H={"User-Agent":"Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=H), timeout=25) as r: return r.read().decode("utf-8","replace")
    except Exception as e: return "ERR "+str(e)
kws=["novela corta juvenil","literatura cubana juvenil","duelo adolescentes abuela","muerte de la abuela novela","padre e hijo novela","amistad intergeneracional","novela de iniciación","realismo mágico juvenil","novela juvenil duelo","realismo mágico cubano","pueblo cubano infancia","novela juvenil cuba","realismo mágico","novela juvenil","libros sobre el duelo","novela cubana"]
res=[]
for k in kws:
    b=get("https://www.amazon.com/s?k="+urllib.parse.quote(k)+"&i=digital-text")
    m=re.search(r'"totalResultCount":\s*(\d+)',b)
    s=get("https://completion.amazon.es/api/2017/suggestions?mid=A1RKKUPIHCS9HS&alias=digital-text&prefix="+urllib.parse.quote(k))
    try: sug=[x["value"] for x in json.loads(s)["suggestions"]]
    except Exception: sug=s[:40]
    res.append({"palabra":k,"amazon_com_kindle_resultados":int(m.group(1)) if m else None,"amazon_es_autocompleta":sug})
    print(k,"|",res[-1]["amazon_com_kindle_resultados"],"|",sug, flush=True)
    time.sleep(2)
json.dump({"fecha":"2026-12-04","fuente":"amazon.com /s?i=digital-text totalResultCount; completion.amazon.es digital-text","datos":res},open("datos/palabras.json","w"),ensure_ascii=False,indent=1)
# departamentos para "realismo mágico" y "novela juvenil"
for k in ["realismo mágico juvenil","realismo mágico novela","novela juvenil español"]:
    b=get("https://www.amazon.com/s?k="+urllib.parse.quote(k)+"&i=digital-text")
    deps=re.findall(r'rh=n%3A(\d+)[^"]*"[^>]*>\s*<span[^>]*>([^<]{3,80})</span>',b)
    print("DEPS",k,[ (n,html.unescape(t)) for n,t in deps][:25])

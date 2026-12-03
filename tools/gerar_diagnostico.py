#!/usr/bin/env python3
"""Pagina de diagnostico (Oferta 1 - ajuste + calculadora) para empresas que ja tem site.
Uso: python3 gerar_diagnostico.py dados.json  -> ../d/<slug>/index.html (uma por empresa)"""
import json, sys, html, pathlib, urllib.parse
ROOT = pathlib.Path(__file__).resolve().parent.parent
MESSENGER = "https://www.facebook.com/messages/t/100070653129857"
CSS = """
:root{--ink:#263C3F;--soft:#5E7070;--sage:#EEF4F0;--cta:#2F7D6D;--ctad:#256657;--blush:#F7E7E2;--line:#E3EAE6;--gold:#E0A22B;--r:22px}
*{box-sizing:border-box}body{margin:0;font-family:"Mulish","Segoe UI",sans-serif;color:var(--ink);line-height:1.65;font-size:1.05rem}
h1,h2,h3{font-family:"Fraunces",Georgia,serif;font-weight:500;line-height:1.15;margin:0 0 .5em}
h1{font-size:clamp(1.9rem,4.6vw,2.8rem)}h2{font-size:clamp(1.4rem,3.2vw,1.9rem)}
p{margin:0 0 1em;max-width:65ch}.wrap{width:min(860px,100% - 36px);margin-inline:auto}
section{padding:52px 0}.tint{background:var(--sage)}
.brand{display:flex;align-items:center;gap:10px;font-family:"Fraunces",Georgia,serif;font-size:1.15rem;padding:18px 0}
.brand span{width:32px;height:32px;border-radius:50%;background:var(--blush);display:grid;place-items:center;color:var(--cta)}
.hero{background:radial-gradient(800px 360px at 90% 0%,var(--blush),rgba(247,231,226,0) 60%),linear-gradient(180deg,var(--sage),#fff);padding:24px 0 48px}
.lede{font-size:1.12rem;color:var(--soft)}
.stat{display:inline-flex;gap:10px;align-items:center;background:#fff;border-radius:999px;padding:8px 16px;box-shadow:0 6px 20px rgba(38,60,63,.07);font-weight:800}
.stars{color:var(--gold)}
.find{background:#fff;border-radius:var(--r);padding:24px;margin-bottom:18px;box-shadow:0 6px 20px rgba(38,60,63,.07)}
.find h3{font-size:1.3rem}.find .n{display:inline-grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--blush);color:var(--cta);font-family:"Fraunces",Georgia,serif;margin-right:8px}
blockquote{margin:12px 0;padding:12px 16px;border-left:4px solid var(--blush);background:#FBF8F6;border-radius:0 12px 12px 0;font-style:italic}
.fix{background:var(--sage);border-radius:12px;padding:12px 16px}
.fix b{color:var(--cta)}
iframe{width:100%;height:1080px;border:0;border-radius:var(--r);background:#fff}
.plans{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:22px 0}
.plan{background:#fff;border-radius:var(--r);padding:22px;box-shadow:0 6px 20px rgba(38,60,63,.07)}
.plan .p{font-family:"Fraunces",Georgia,serif;font-size:1.9rem;line-height:1.1}.plan .p small{font-size:1rem;color:var(--soft)}
ul.inc{padding-left:20px;margin:10px 0 0}ul.inc li::marker{color:var(--cta)}
.btn{display:inline-flex;background:var(--cta);color:#fff;font-weight:800;text-decoration:none;border-radius:999px;padding:16px 30px;box-shadow:0 10px 24px rgba(47,125,109,.28)}
.btn:hover{background:var(--ctad)}
.src{font-size:.85rem;color:var(--soft)}

.vis{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px}
.vis figure{margin:0;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 6px 20px rgba(38,60,63,.07)}
.vis img{width:100%;display:block}
.vis figcaption{padding:10px 14px;font-weight:800;font-size:.95rem}
.vis .antes figcaption{color:#9A5B4B}.vis .depois figcaption{color:var(--cta)}
.proof{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start;margin-top:10px}
.proof img{width:100%;border-radius:14px;box-shadow:0 6px 20px rgba(38,60,63,.07)}
@media(max-width:700px){.vis,.proof{grid-template-columns:1fr}}
footer{padding:26px 0;color:var(--soft);font-size:.9rem;border-top:1px solid var(--line)}
@media(max-width:700px){.plans{grid-template-columns:1fr}iframe{height:1250px}}
"""

def esc(x): return html.escape(str(x))

def build(c):
    finds = ""
    for i, f in enumerate(c["achados"], 1):
        q = f'<blockquote>"{esc(f["citacao"])}"<br><span class="src">— avaliação no Google</span></blockquote>' if f.get("citacao") else ""
        finds += f'<div class="find"><h3><span class="n">{i}</span>{esc(f["titulo"])}</h3><p>{esc(f["texto"])}</p>{q}<div class="fix"><b>O ajuste:</b> {esc(f["ajuste"])}</div></div>'
    rev = f'<img src="../img/{c["img"]}_review.jpg" alt="Avaliação real no Google (nome ocultado)">' if c.get("review_img") else ""
    calc = "../../calc/?name=" + urllib.parse.quote(c["empresa"])
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{esc(c['empresa'])}: o que os seus clientes dizem e o seu site ainda não mostra</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Mulish:wght@400;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="hero"><div class="wrap"><div class="brand"><span>✦</span>Schedule Cheio</div>
<h1>{esc(c['dono'])}, os seus clientes já disseram o que o seu site precisa mostrar.</h1>
<p class="lede">Lemos as avaliações mais recentes da {esc(c['empresa'])} no Google e comparamos com o seu site. Encontramos 3 ajustes simples, sem refazer nada, que transformam mais visitas em agendamentos.</p>
<span class="stat"><span class="stars">★</span> {esc(c['nota'])} · {esc(c['avaliacoes'])} avaliações no Google</span>
</div></header>
<section><div class="wrap"><h2>Como está e como pode ficar</h2>
<p>À esquerda, o topo do seu site hoje. À direita, o mesmo espaço com os ajustes: a sua nota do Google, as palavras dos seus clientes e o preço a um clique.</p>
<div class="vis"><figure class="antes"><img src="../img/{c["img"]}_antes.jpg" alt="Topo do site hoje"><figcaption>Hoje</figcaption></figure><figure class="depois"><img src="../img/{c["img"]}_depois.jpg" alt="Topo do site com os ajustes"><figcaption>Com os ajustes</figcaption></figure></div>
<h2 style="margin-top:40px">O que o Google já mostra sobre você</h2>
<p>Este é o seu perfil no Google Maps hoje. Os temas destacados são calculados pelo próprio Google a partir das suas avaliações, e quase nada disso aparece no seu site.</p>
<div class="proof"><img src="../img/{c["img"]}_google.jpg" alt="Avaliações no Google">{rev}</div>
</div></section>
<section class="tint"><div class="wrap"><h2>3 ajustes, com as palavras dos seus clientes</h2>{finds}</div></section>
<section><div class="wrap">
<h2>Ajuste mais importante, já pronto: preço na hora</h2>
<p>O cliente americano quer saber o preço antes de ligar. Esta é a calculadora que entra no seu site atual, com o nome da sua empresa. Mexa nela abaixo. Os valores aqui são de exemplo; no seu site, colocamos a sua tabela.</p>
<iframe src="{calc}" title="Calculadora de preço {esc(c['empresa'])}" loading="lazy"></iframe>
</div></section>
<section><div class="wrap">
<h2>Quer que a gente faça os ajustes?</h2>
<div class="plans">
<div class="plan"><div class="p">$197 <small>+ $29/mês</small></div><ul class="inc"><li>Calculadora no seu site atual, com a sua tabela</li><li>Os 3 ajustes acima</li><li>Pronto em até 72h, sem refazer o site</li></ul></div>
<div class="plan"><div class="p">$497 <small>+ $97/mês</small></div><ul class="inc"><li>Site novo completo, no modelo que mostramos</li><li>Calculadora, avaliações e agendamento</li><li>Só paga se aprovar o site</li></ul></div>
</div>
<a class="btn" href="{MESSENGER}" target="_blank" rel="noopener">Quero os ajustes</a>
<p class="src" style="margin-top:18px">Feito a partir de dados públicos: as suas avaliações no Google e o seu site, em {esc(c['data'])}.</p>
</div></section>
<footer><div class="wrap">Schedule Cheio · Ajudamos empresas de limpeza brasileiras nos EUA a fechar mais clientes.</div></footer>
</body></html>"""

if __name__ == "__main__":
    for c in json.load(open(sys.argv[1])):
        out = ROOT / "d" / c["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build(c), encoding="utf-8")
        print(out)

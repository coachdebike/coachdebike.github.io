#!/usr/bin/env python3
"""Gera a pagina de entrega personalizada da Schedule Cheio.

Uso: python3 gerar_pagina.py lead.json
lead.json: {"slug","nome","cidade","estado","negocio","tem_llc",
            "voce": {"encontrada": bool, "nota": float|None, "avaliacoes": int|None, "site": bool},
            "concorrentes": [{"nome","nota","avaliacoes","site"}], "exemplo": bool}
Grava em ../p/<slug>/index.html
"""
import json, sys, html, pathlib

MESSENGER = "https://m.me/100070653129857?text=" + __import__("urllib.parse").parse.quote("Oi Michel! Vi a página e quero conversar.")
ROOT = pathlib.Path(__file__).resolve().parent.parent

MSGS = [
 ("Quando alguém pede orçamento",
  "Responda o mais rápido que puder. Quem responde primeiro tem mais chance de fechar.",
  "Hi {cliente}! This is {voce} from {negocio}. Thanks for reaching out! To give you an exact price, could you tell me how many bedrooms and bathrooms you have, the approximate square footage, and if you have any pets? I have openings this {dia1} and {dia2}."),
 ("Para mandar o preço",
  "Dê o preço com confiança, sem pedir desculpa, e já ofereça a data.",
  "Thank you! For a {tipo} clean of your home, the price is ${preco}. That includes {inclui}. I can come on {dia1} at {hora}. Would that work for you?"),
 ("Quando o cliente some (2 dias depois)",
  "Muita gente só responde no segundo contato. Mande uma vez, sem insistir.",
  "Hi {cliente}, just checking in. I still have {dia1} open if you'd like me to take care of your home. No pressure at all, just let me know!"),
 ("Para confirmar o agendamento",
  "Evita confusão com chave, alarme e pets no dia.",
  "You're all set for {dia1} at {hora}! Quick questions so everything goes smoothly: how will I get in (key, lockbox or garage code)? Any pets I should know about? Anything you'd like me to focus on?"),
 ("Para pedir avaliação no Google (no dia da limpeza)",
  "Peça para TODOS os clientes, não só os mais felizes. É a regra do Google e o que mais traz cliente novo.",
  "Thank you so much for having me today, {cliente}! If you have a minute, a Google review would mean the world to my small business: {link}. Thank you!"),
 ("Quando dizem que está caro",
  "Não baixe o preço de cara. Mostre o que está incluso e ofereça uma opção menor.",
  "I understand! My price includes moving furniture to clean underneath, the same cleaner every visit, and a free re-clean if anything is missed. If you'd like, I can do a smaller first clean focused on the kitchen and bathrooms for ${menor}."),
 ("Para pedir indicação (cliente feliz)",
  "Cliente satisfeito indica, mas só se você pedir.",
  "I'm so glad you're happy with the cleaning! I have a couple of openings this month. If a friend or neighbor is looking for a cleaner, I'd be grateful if you passed my number along."),
]

CSS = """
:root{--ink:#263C3F;--soft:#5E7070;--sage:#EEF4F0;--sage2:#E1ECE5;--cta:#2F7D6D;--ctad:#256657;--blush:#F7E7E2;--line:#E3EAE6;--gold:#E0A22B;--r:22px}
*{box-sizing:border-box}body{margin:0;font-family:"Mulish","Segoe UI",sans-serif;color:var(--ink);background:#fff;line-height:1.65;font-size:1.05rem}
h1,h2,h3{font-family:"Fraunces",Georgia,serif;font-weight:500;line-height:1.15;margin:0 0 .5em;letter-spacing:-.01em}
h1{font-size:clamp(2rem,5vw,3rem)}h2{font-size:clamp(1.5rem,3.4vw,2.1rem)}
p{margin:0 0 1em;max-width:65ch}.wrap{width:min(860px,100% - 36px);margin-inline:auto}
section{padding:56px 0}.tint{background:var(--sage)}
.brand{display:flex;align-items:center;gap:10px;font-family:"Fraunces",Georgia,serif;font-size:1.2rem;padding:18px 0}
.brand span{width:32px;height:32px;border-radius:50%;background:var(--blush);display:grid;place-items:center;color:var(--cta)}
.hero{background:radial-gradient(800px 360px at 90% 0%,var(--blush),rgba(247,231,226,0) 60%),linear-gradient(180deg,var(--sage),#fff);padding:28px 0 56px}
.lede{font-size:1.15rem;color:var(--soft)}
.card{background:#fff;border-radius:var(--r);padding:24px;box-shadow:0 6px 20px rgba(38,60,63,.07)}
table{width:100%;border-collapse:collapse;font-size:.97rem}th,td{padding:12px 10px;border-bottom:1px solid var(--line);text-align:left}
th{font-family:"Fraunces",Georgia,serif;font-weight:600}td.n{text-align:right;white-space:nowrap}
.you td{background:var(--blush);font-weight:800}
.stars{color:var(--gold)}.yes{color:var(--cta);font-weight:800}.no{color:#B0645A;font-weight:800}
table{width:100%;table-layout:fixed;border-collapse:collapse}td,th{overflow-wrap:anywhere}th.n,td.n{width:4.6em}td[colspan]{white-space:normal;width:auto}@media(max-width:480px){table{font-size:.85rem}th.n,td.n{width:3.9em}}
.pick{display:block;text-align:center;margin-top:14px;background:var(--cta);color:#fff;font-weight:800;padding:12px 16px;border-radius:999px;text-decoration:none}
.insight{margin-top:18px;background:var(--sage);border-radius:14px;padding:14px 16px}
.msg{margin-bottom:18px}.msg h3{font-size:1.2rem;margin-bottom:4px}.msg .why{color:var(--soft);font-size:.95rem;margin-bottom:8px}
.box{position:relative;background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:14px 16px 46px;font-size:.98rem}
.copy{position:absolute;right:10px;bottom:10px;font:800 .85rem "Mulish",sans-serif;background:var(--sage);color:var(--cta);border:0;border-radius:999px;padding:7px 14px;cursor:pointer}
.copy.ok{background:var(--cta);color:#fff}
.tip{font-size:.9rem;color:var(--soft)}
ol.steps{padding-left:0;list-style:none;counter-reset:s;margin:0}
ol.steps li{counter-increment:s;position:relative;padding:0 0 22px 58px}
ol.steps li::before{content:counter(s);position:absolute;left:0;top:0;width:42px;height:42px;border-radius:50%;background:var(--blush);color:var(--cta);display:grid;place-items:center;font-family:"Fraunces",Georgia,serif;font-size:1.3rem}
ol.steps b{display:block;font-family:"Fraunces",Georgia,serif;font-weight:600;font-size:1.15rem}
.offer{background:radial-gradient(700px 300px at 50% 0%,var(--blush),rgba(247,231,226,0) 70%),var(--sage)}
.plans{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:22px 0}
.plan{background:#fff;border-radius:var(--r);padding:22px;box-shadow:0 6px 20px rgba(38,60,63,.07)}
.plan .p{font-family:"Fraunces",Georgia,serif;font-size:2rem;line-height:1.1}.plan .p small{font-size:1rem;color:var(--soft)}
ul.inc{padding-left:20px;margin:10px 0 0}ul.inc li::marker{color:var(--cta)}
.btn{display:inline-flex;justify-content:center;align-items:center;background:var(--cta);color:#fff;font-weight:800;text-decoration:none;border-radius:999px;padding:16px 30px;font-size:1.05rem;box-shadow:0 10px 24px rgba(47,125,109,.28)}
.btn:hover{background:var(--ctad)}
.demo{display:block;margin-top:10px;font-weight:700;color:var(--cta)}
.note{background:#FFF7E0;border-radius:12px;padding:10px 14px;font-size:.9rem}
footer{padding:28px 0;color:var(--soft);font-size:.9rem;border-top:1px solid var(--line)}
@media(max-width:700px){.plans{grid-template-columns:1fr}th,td{padding:10px 6px;font-size:.9rem}}
"""

JS = """
document.querySelectorAll('.copy').forEach(function(b){b.addEventListener('click',function(){
 var t=b.parentNode.querySelector('.t').innerText;
 (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='Copiado!';b.classList.add('ok');setTimeout(function(){b.textContent='Copiar';b.classList.remove('ok')},1800)}).catch(function(){var r=document.createRange();r.selectNodeContents(b.parentNode.querySelector('.t'));var s=getSelection();s.removeAllRanges();s.addRange(r)});
})});
"""

def esc(x): return html.escape(str(x))

def stars(n):
    return '<span class="stars">★</span> ' + (f"{n:.1f}" if n else "—")

def build(d):
    nome, cidade, estado = d["nome"], d["cidade"], d.get("estado", "")
    loc = f"{cidade}, {estado}" if estado else cidade
    voce = d.get("voce", {})
    concs = d.get("concorrentes", [])[:5]
    from urllib.parse import quote
    base = "https://m.me/100070653129857?text="
    M_297 = base + quote(f"Oi Michel! Sou {nome}, de {cidade}. Quero o plano de $297 + $29/mês.")
    M_89 = base + quote(f"Oi Michel! Sou {nome}, de {cidade}. Quero o plano de $0 de entrada + $89/mês.")
    promo = '' if d.get('promo') is False else '<li><b>Preço de dezembro:</b> quem fechar até 31/12 paga $89/mês enquanto ficar. A partir de 1º de janeiro, novos clientes pagam $118/mês.</li>'
    rows = ""
    for c in concs:
        rows += f"<tr><td>{esc(c['nome'])}</td><td class='n'>{stars(c.get('nota'))}</td><td class='n'>{c.get('avaliacoes') or 0}</td><td class='n {'yes' if c.get('site') else 'no'}'>{'Sim' if c.get('site') else 'Não'}</td></tr>"
    if voce.get("encontrada"):
        rows += f"<tr class='you'><td>{esc(d.get('negocio') or 'Você')} (você)</td><td class='n'>{stars(voce.get('nota'))}</td><td class='n'>{voce.get('avaliacoes') or 0}</td><td class='n'>{'Sim' if voce.get('site') else 'Não'}</td></tr>"
    else:
        rows += f"<tr class='you'><td>{esc(d.get('negocio') or nome)} (você)</td><td class='n' colspan='3'>Não encontramos você entre os 10 primeiros</td></tr>"
    media_av = round(sum((c.get('avaliacoes') or 0) for c in concs) / len(concs)) if concs else 0
    com_site = sum(1 for c in concs if c.get('site'))
    if voce.get("encontrada"):
        insight = f"Quem aparece no topo em {esc(cidade)} tem em média <b>{media_av} avaliações</b>. Você tem <b>{voce.get('avaliacoes') or 0}</b>. {com_site} de {len(concs)} têm site. A diferença entre você e o topo é principalmente avaliações e site, e as duas coisas dá para resolver."
    else:
        insight = f"Quando uma família procura <i>house cleaning</i> em {esc(cidade)}, ela vê essas empresas primeiro, com média de <b>{media_av} avaliações</b>. Se você ainda não tem perfil no Google com avaliações, ela não chega até você. {com_site} de {len(concs)} têm site. Você não precisa ser a maior; precisa aparecer e passar confiança."
    msgs = ""
    for t, why, en in MSGS:
        msgs += f"<div class='msg'><h3>{esc(t)}</h3><p class='why'>{esc(why)}</p><div class='box'><div class='t'>{esc(en)}</div><button class='copy' type='button'>Copiar</button></div></div>"
    exemplo = "<p class='note'>Página de exemplo. Os dados de concorrentes abaixo são ilustrativos.</p>" if d.get("exemplo") else ""
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{esc(nome)}, seu plano para conseguir clientes em {esc(cidade)} | Schedule Cheio</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Mulish:wght@400;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="hero"><div class="wrap">
<div class="brand"><span>✦</span>Schedule Cheio</div>{exemplo}
<h1>{esc(nome)}, aqui está o seu plano para ter clientes americanos diretos em {esc(cidade)}.</h1>
<p class="lede">Sem pagar por lead, sem comprar agenda e sem depender de empresa. São quatro partes: quem está pegando os clientes da sua cidade hoje, as mensagens prontas em inglês para fechar, como não perder ligação de cliente e os 3 primeiros passos.</p>
</div></header>

<section><div class="wrap">
<h2>1. Quem aparece quando uma família procura faxina em {esc(loc)}</h2>
<p>Buscamos <i>house cleaning {esc(cidade)}</i> no Google Maps, do jeito que o cliente americano faz.</p>
<div class="card"><table><thead><tr><th>Empresa</th><th class="n">Nota</th><th class="n">Avaliações</th><th class="n">Site</th></tr></thead><tbody>{rows}</tbody></table>
<div class="insight">{insight}</div></div>
</div></section>

<section class="tint"><div class="wrap">
<h2>2. Mensagens prontas em inglês</h2>
<p>Troque o que está entre chaves, como <b>{{cliente}}</b> e <b>{{dia1}}</b>, e envie. Funciona no texto (SMS), no WhatsApp e no Messenger.</p>
{msgs}
<p class="tip">Dica: salve essas mensagens como "respostas rápidas" no seu celular. Responder em minutos, não em horas, é o que mais fecha casa nova.</p>
</div></section>

<section><div class="wrap">
<h2>3. Como não perder nenhuma ligação</h2>
<p>Quem liga pedindo orçamento e cai na caixa postal costuma ligar para a próxima da lista. Você não precisa atender no meio de uma casa; precisa que a pessoa espere o seu retorno.</p>
<div class='msg'><h3>Mensagem da sua caixa postal</h3><p class='why'>Grave com a sua voz. Ela diz por que você não atendeu e pede o que você precisa para retornar.</p><div class='box'><div class='t'>Hi, you've reached {{seu nome}} from {{sua empresa}}. I'm probably cleaning a home right now, so I can't pick up. Please leave your name, your zip code and the best time to call you back, and I'll return your call today. You can also text this number. Thank you!</div><button class='copy' type='button'>Copiar</button></div></div>
<div class='msg'><h3>SMS logo depois de uma ligação perdida</h3><p class='why'>Mande assim que sair da casa. Muita gente prefere responder por texto.</p><div class='box'><div class='t'>Hi! This is {{seu nome}} from {{sua empresa}}. Sorry I missed your call, I was in the middle of a cleaning. How can I help? If you need a quote, just send me your zip code and the size of your home.</div><button class='copy' type='button'>Copiar</button></div></div>
<p class="tip">Dica: coloque o seu horário de atendimento no perfil do Google. Quem liga fora do horário já sabe que você retorna depois.</p>
</div></section>

<section class="tint"><div class="wrap">
<h2>4. Os 3 primeiros passos</h2>
<ol class="steps">
<li><b>Crie (ou arrume) o seu perfil no Google Maps</b>Em google.com/business, cadastre como "House cleaning service", escolha "atendo na casa do cliente" para esconder seu endereço e marque as cidades que você atende. O Google costuma pedir uma verificação por vídeo; faça com calma, mostrando seu material de trabalho.</li>
<li><b>Consiga as 5 primeiras avaliações esta semana</b>Mande a mensagem de avaliação (a 5ª acima) para <i>todos</i> os seus clientes atuais. Cinco avaliações já tiram você do zero, e a família americana confia mais em quem tem avaliação.</li>
<li><b>Tenha um lugar para mandar o cliente</b>Um site simples com seu preço, suas fotos e um botão de ligar faz o cliente confiar antes de falar com você. Sem ele, você depende de convencer cada pessoa por mensagem.</li>
</ol>
</div></section>

<section class="offer"><div class="wrap">
<h2>Quer que a gente faça isso por você?</h2>
<p>Você continua limpando casas. A gente monta tudo em 72 horas: site em inglês com calculadora de preço, seu perfil no Google configurado, seus perfis no Thumbtack e no Nextdoor escritos em inglês, e um cartão com QR code para pedir avaliações.</p>
<a class="demo" href="https://coachdebike.github.io/demo/" target="_blank" rel="noopener">Veja um exemplo de site que fazemos</a>
<div class="plans">
<div class="plan"><div class="p">$297 <small>+ $29/mês</small></div><ul class="inc"><li>Tudo montado em 72h</li><li>Hospedagem e ajustes no site</li><li>Sem fidelidade</li></ul><a class="pick" href="{M_297}" target="_blank" rel="noopener">Quero este plano</a></div>
<div class="plan"><div class="p">$0 <small>de entrada + $89/mês</small></div><ul class="inc"><li>Tudo montado em 72h</li><li>Hospedagem e ajustes no site</li><li>Mensalidade paga no início do mês</li>{promo}</ul><a class="pick" href="{M_89}" target="_blank" rel="noopener">Quero este plano</a></div>
</div>
<p><b>Garantia:</b> site no ar em 72h, ou devolvemos o primeiro pagamento.</p>
<a class="btn" href="{MESSENGER}" target="_blank" rel="noopener">Quero que façam por mim</a>
</div></section>
<footer><div class="wrap">Schedule Cheio · Ajudamos brasileiras que trabalham com limpeza nos EUA a ter clientes próprios.</div></footer>
<script>{JS}</script></body></html>"""

if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    out = ROOT / "p" / d["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(d), encoding="utf-8")
    print(out)

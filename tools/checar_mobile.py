"""Uso: python3 checar_mobile.py caminho/index.html [...]
Abre cada página em 360, 375 e 390 px e falha se alguma coisa passar da largura da tela."""
import sys, asyncio
from playwright.async_api import async_playwright
async def main(paths):
    ok = True
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for path in paths:
            for w in (360, 375, 390):
                pg = await b.new_page(viewport={'width': w, 'height': 800})
                await pg.goto('file://' + path); await pg.wait_for_timeout(400)
                sw = await pg.evaluate("document.documentElement.scrollWidth")
                if sw > w:
                    ok = False
                    culp = await pg.evaluate(f"""()=>[...document.querySelectorAll('body *')].filter(e=>e.scrollWidth>{w}||e.getBoundingClientRect().right>{w}+1).slice(-3).map(e=>e.tagName+'.'+e.className)""")
                    print(f"FALHOU {path} em {w}px: largura {sw}px; elementos: {culp}")
                await pg.close()
        await b.close()
    print("OK: nada passa da tela" if ok else "CORRIGIR ANTES DE ENVIAR")
    sys.exit(0 if ok else 1)
asyncio.run(main([__import__('os').path.abspath(x) for x in sys.argv[1:]]))

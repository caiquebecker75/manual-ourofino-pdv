"""Modelo de relatório de visita (genérico, para qualquer promotor, agência ou distribuidor).
Pedido da Ourofino na reunião de 04/12: o guia mostra os blocos que o relatório cobre e oferece o modelo completo para baixar.
    python3 tools/v6/modelo_relatorio.py   ->  downloads/modelo-relatorio-visita.pdf (e o .html de origem)"""
import os, subprocess, sys, tempfile, time

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, "downloads")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

def linhas(n, cols):
    return "".join("<tr>" + "".join("<td></td>" for _ in range(cols)) + "</tr>" for _ in range(n))

def caixa(t): return f'<span class="o"><span class="cx"></span>{t}</span>'

HTML = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Modelo de relatório de visita · Ourofino</title>
<link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">
<style>
@page{{size:A4;margin:14mm 14mm 14mm}}
*{{box-sizing:border-box}}
body{{margin:0;font:400 10pt/1.4 Poppins,Arial,sans-serif;color:#072047}}
.cab{{display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid #10AD31;padding-bottom:8px;margin-bottom:10px}}
.cab img{{height:26px}}
h1{{font:400 20pt/1.1 'Young Serif',Georgia,serif;margin:0}}
.sub{{font-size:8.5pt;color:#5B677A;margin:2px 0 0}}
h2{{font:600 9pt/1 Poppins;letter-spacing:.12em;text-transform:uppercase;color:#0A7F23;margin:14px 0 6px;display:flex;align-items:center;gap:8px}}
h2 i{{font-style:normal;display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:#072047;color:#fff;font-size:8pt;letter-spacing:0}}
.grade{{display:grid;grid-template-columns:repeat(3,1fr);gap:6px 14px}}
.f{{border-bottom:1px solid #9AA4B2;padding:14px 0 2px;font-size:8pt;color:#5B677A}}
.op{{display:flex;flex-wrap:wrap;gap:4px 22px;font-size:9pt}}
.o{{white-space:nowrap}}
.cx{{display:inline-block;width:10px;height:10px;border:1.3px solid #072047;border-radius:2px;margin-right:6px;vertical-align:-1px}}
table{{width:100%;border-collapse:collapse;font-size:8.5pt}}
th{{text-align:left;font-weight:600;background:#EAF6EE;padding:4px 6px;border:1px solid #C9D1DB}}
td{{height:20px;border:1px solid #C9D1DB}}
.lin{{border-bottom:1px solid #9AA4B2;height:20px}}
.nota{{font-size:8pt;color:#5B677A;margin:4px 0 0}}
.qb{{page-break-before:always}}
.rod{{margin-top:12px;font-size:7.5pt;color:#7A8597;border-top:1px solid #D5DAE1;padding-top:6px}}
</style></head><body>
<div class="cab"><div><h1>Relatório de visita</h1><p class="sub">Modelo para registrar cada loja no mesmo dia da visita. Use no papel ou copie para o formulário que você já usa.</p></div>
<img src="../assets/marca/logo-positivo.svg" alt="Ourofino Saúde Animal"></div>
<div class="grade"><div class="f">Data</div><div class="f">Loja</div><div class="f">Cidade e bairro</div>
<div class="f">Promotor(a)</div><div class="f">Agência ou distribuidor</div><div class="f">Chegada e saída</div></div>
<h2>Tipo do dia</h2><div class="op">{caixa("Gestão de loja")}{caixa("Abordagem")}</div>

<h2><i>1</i>Fotos</h2>
<div class="op">{caixa("Gôndola inteira antes")}{caixa("Gôndola inteira depois")}{caixa("Produtos principais")}{caixa("Materiais instalados")}</div>
<p class="nota">Do mesmo lugar e no mesmo ângulo, sem pessoas no quadro. Nome da loja e data em cada foto.</p>

<h2><i>2</i>Produtos principais: frentes e validade</h2>
<table><tr><th style="width:34%">Produto</th><th>Tem na gôndola?</th><th>Frentes</th><th>Validade mais próxima</th><th style="width:26%">Observação</th></tr>{linhas(10, 5)}</table>

<h2><i>3</i>Ruptura</h2>
<table><tr><th style="width:40%">Produto em falta</th><th>Tem no estoque da loja?</th><th>Reposto na visita?</th><th>Quem foi avisado</th></tr>{linhas(4, 4)}</table>

<h2><i>4</i>Checkout (área do caixa)</h2>
<div class="op">{caixa("Tem produto Ourofino no checkout")}{caixa("Não tem")}</div><div class="lin"></div>

<div class="qb"></div>
<h2><i>5</i>Preço</h2>
<div class="op">{caixa("A loja precifica")}{caixa("A loja não precifica")}</div>
<div class="f">Produtos sem preço ou com etiqueta errada</div>

<h2><i>6</i>Concorrência</h2>
<div class="op">{caixa("Tem campanha ativa de outra marca")}{caixa("Não tem")}</div>
<div class="f">Onde está e que tipo de ação é (sem fotos de pessoas)</div>

<h2><i>7</i>Materiais de PDV</h2>
<table><tr><th style="width:34%">Material</th><th>Já estava na loja</th><th>Instalado hoje</th><th>Precisa repor</th></tr>{linhas(6, 4)}</table>

<h2><i>8</i>Abordagem (só no dia de abordagem)</h2>
<div class="grade"><div class="f">Tutores abordados</div><div class="f">Produtos mais indicados</div><div class="f">Dúvidas mais comuns</div></div>

<h2><i>9</i>Combinado com a loja e pendências</h2>
<div class="lin"></div><div class="lin"></div><div class="lin"></div>
<h2><i>10</i>Próxima visita</h2>
<div class="grade"><div class="f">Data prevista</div><div class="f" style="grid-column:span 2">O que fazer nesta loja na próxima visita</div></div>
<h2>Avisar o supervisor</h2>
<div class="op">{caixa("Falta repetida sem estoque")}{caixa("Produto vencido")}{caixa("Loja não deixou trabalhar")}{caixa("Pedido de preço, prazo ou desconto")}</div>
<p class="rod">Guia de Execução no PDV · Ourofino · modelo genérico de relatório de visita. Quem usa aplicativo de visitas registra os mesmos blocos no aplicativo.</p>
</body></html>"""

def main():
    os.makedirs(OUT, exist_ok=True)
    h = os.path.join(OUT, "modelo-relatorio-visita.html"); pdf = os.path.join(OUT, "modelo-relatorio-visita.pdf")
    open(h, "w", encoding="utf-8").write(HTML)
    perfil = tempfile.mkdtemp(prefix="modelo-")
    if os.path.exists(pdf): os.remove(pdf)
    p = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
                          "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", "file://" + h], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        if os.path.exists(pdf) and os.path.getsize(pdf) > 0: time.sleep(2); break
        time.sleep(1)
    p.kill()
    print(pdf, os.path.getsize(pdf) if os.path.exists(pdf) else "não gerou")

if __name__ == "__main__":
    main()

# Guia de Execução no PDV · Ourofino

Guia interativo de execução no ponto de venda para promotores, vendedores do distribuidor e equipes de loja. *Tá bem cuidado.*

**Link ao vivo:** https://projetos.75lab.com.br/manual-ourofino-pdv/

- Cronograma das 5 etapas de aprovação: `cronograma/`
- Apresentação de cada etapa: `apresentacao/etapa-N/` (as versões anteriores ficam em `apresentacao/etapa-1/v1/` e `v2/` e em `apresentacao/etapa-2/v1/`; a etapa 1 está travada como foi enviada)
- App de exemplo do relatório da visita: `app-relatorio/` · modelo para preencher à mão: `downloads/modelo-relatorio-visita.pdf`
- Histórico e versões congeladas: `versoes/CHANGELOG.md`

Abre no celular e no computador. O botão **PDF** gera a versão impressa em A4 paisagem. O botão **Revisão** mostra as notas que aguardam validação da Ourofino.

## O que tem dentro (versão 20, 70 páginas diagramadas como livro)

- Pré-capa, capa, objetivo do guia, "Como utilizar o guia" e sumário. Toda dica do guia é uma **Pílula de Trade**: a pílula grande, para fora da caixa azul.
- Ordem pedida pela Ourofino em dezembro de 2026: 1. O que é Trade Marketing · 2. Visitando o PDV · 3. Relacionamento, postura e quem decide · 4. Jornada do Shopper · 5. Materiais de PDV (MPDV) · 6. Ponto natural e ponto extra · 7. Cross merchandising e cross sell · 8. Produtos Foco · 9. Custo-benefícios e vantagens · 10. Organizando a gôndola · 11. Prateleira ideal · 12. Checklist e considerações finais · 13. Teste final.
- Vocabulário da Ourofino: Responsável Pet, sell in, sell out, sell through, MPDV, produtos foco.
- Relação de 19 peças de MPDV, gôndolas montadas com as embalagens reais, mapas de calor por canal, produtos foco com a frase de balcão, comparadores de antes e depois e diagramas da operação.
- Checklist da visita que fica salvo no celular e teste final com dez situações de loja, uma pergunta por vez.
- Ensaio fotográfico próprio de cães e gatos nas cores da Ourofino, fotos de loja com as embalagens reais e ícones animados.
- Cada página tem composição própria, com cabeço, fólio, legendas e notas de fonte, como num livro.
- As fichas de 33 produtos saíram do guia na versão 18 e ficam guardadas em `conteudo-v6/_reserva/`.

## Como editar

O texto fica em `conteudo-v6/capNN.md` (o `@layout` de cada bloco escolhe a composição da página), um bloco `===` por slide (tipos de slide em `conteudo-v4/_ESPEC.md`, mais `galeria`, `produtos`, `checklist`, `quiz` e `contracapa` da v5). Depois de editar:

```bash
python3 tools/v6/livro.py
```

O comando gera o `index.html`. Não edite o `index.html` à mão.

- Motor de slides: `tools/deck/` (estrutura.css, visual.css, deck.js, icones.py) · diagramas: `tools/diagramas.py`
- Fotos do ensaio: `python3 tools/v6/ensaio.py` gera no ChatGPT (Codex) as que faltam em `assets/ia/`; o `livro.py` converte para `assets/img/v6/`

## Versões anteriores

Ficam congeladas em `versoes/`, com o histórico em `versoes/CHANGELOG.md`.

---

Identidade visual Ourofino Saúde Animal · desenvolvido por **75 LAB**.

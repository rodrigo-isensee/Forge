---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-predicado-parecer-unico
commit: 35d980ae6cb0ef9393f09e75c8012d0dbeb2de4f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1442, E1.1886)

Escopo (diff contra a develop a38a4377): `e_parecer` e `SUBPASTAS_RECUSADAS` em `bin/forge_pareceres.py:28-47`, a adoção em `bin/forge-changelog:334-338,384`, o mapa de `bin/forge-testes:215-219`, testes, mutantes e o fragmento. O head 35d980ae só traz merges da develop depois do código (E1.1807).

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 1 · informativa 2.

- ci: 35d980ae6cb0ef9393f09e75c8012d0dbeb2de4f verde

## Gatilhos
Gatilhos: controle do Forge (o predicado decide a isenção de fragmento no `forge-changelog conferir`, RELEASE-PR-SO-PARECER).

## Achados
- A1 (recomendado) bin/forge-changelog:376 · não explorável: o atalho de fechamento ainda usa o prefixo cru (`startswith(PASTAS_DE_PARECER)`), não `e_parecer`: fechamento com docs/security/aceites/ ou link em docs/ passa sem fragmento (sondado no conferir real). Só pula a linha de changelog; cartão ao autor.

## Sondas

## Detalhe dos achados
Ataques do brief, contra o head, com o predicado chamado direto (sem e com a raiz) e o `forge-changelog conferir` real em repositório temporário (`python3 -I`, ambiente limpo):

1. **Não parecer reconhecido como parecer.** Pasta vizinha ou nome parecido (`docs/reviews.md`, `docs/reviewsx/a.md`, `docs/security-x/a.md`, `docs/ux/a.md`, `docs/pedidos/a.md`, `Docs/reviews/a.md`, `docs/QA/a.md`, a pasta sem barra, `bin/`, `tests/`, `.github/`): todos `False`. Renomear `bin/x` para `docs/qa/x.md`: o `--no-renames` (`bin/forge-changelog:361`) mostra a remoção em `bin/` e o conferir exige fragmento. Nome com espaço ou não ASCII: o `split()` e a aspa do git quebram o caminho e o resultado é recusa (falha fechada). Arquivo só com cabeçalho em `docs/qa/` passa: o predicado é de caminho, por desenho; o conteúdo é do `forge-check docs` e do gate do CI. Recusado.
2. **Parecer de verdade recusado.** `docs/{security,reviews,qa,devops}/v049-*.md`, `docs/security/aceites.md` e `docs/security/ameacas-v049.md` (arquivo, não pasta): `True` sem e com a raiz; o conferir real de um PR só com `docs/security/v049-x.md` devolve `ok: PR só de parecer`. `conferir-release` (`bin/forge-changelog:402`, chamado por `scripts/conferir-release.py:42`) não usa o predicado; o import do módulo ao lado falha fechado se faltar. Mantido.
3. **`..`, link ou fora de docs/.** `..`, `.`, segmento vazio, barra inicial ou final, barra invertida e `Aceites`/`ACEITES`/`aceitesX`: `False` (`bin/forge_pareceres.py:41-46`). Com a raiz: link relativo e absoluto na pasta, `docs/` inteiro como link e link quebrado: `False` (`:47`); conferir real com link em `docs/security/` para `bin/x` e com `docs/security/Aceites/a.md` exige fragmento. Recusado no atalho de parecer; a exceção é A1.

A1 (baixa): evidência `bin/forge-changelog:376`; caminho: um PR que apaga fragmentos já fechados no CHANGELOG e junta uma mudança em `docs/security/aceites/` (ou um link em `docs/`) cai em `conferir_fechamento` e passa (sondado: `(0, 'ok: fechamento de 1 fragmento(s), linhas no CHANGELOG')`); só o changelog deixa de pedir a linha: a pasta `aceites/` segue guardada pelo hook `conformidade` e pelo gate do CI. Correção mínima: `outras = [m for m in mudou if not e_parecer(m, Path.cwd())]` e um caso no `ConferirComLigacao`. Esforço P. Dono: o autor do PR (E1.1807).

Informativa 1: o gate do atalho do CI (`.github/workflows/ci.yml:521-522`) e `.github/workflows/obsoletas.yml:42` mantêm a própria regra em shell, sem a caixa nem o link do predicado único; fora do delta e sem ganho (o arquivo em `Aceites/` ou o link não muda o código provado). Cartão ao `devops-engineer` se o dono quiser um predicado só.

Informativa 2: arquivo de qualquer tipo ou subpasta dentro das quatro pastas (`docs/reviews/x.py`, `docs/qa/sub/evil.sh`) segue parecer, como antes do PR; nada o executa.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática e sondas locais em temporário; gitleaks, semgrep, osv-scanner, zizmor e actionlint ausentes no PATH (lacuna registrada; a varredura roda no CI). A prova completa é o CI do head (linha `ci:` acima).

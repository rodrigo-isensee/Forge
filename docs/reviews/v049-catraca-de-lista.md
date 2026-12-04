---
tipo: review
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-catraca-de-lista
commit: 511ce53f3acebc3a650a312698bd42061319520f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: release-0.48.8 (E3.4, PR 1181, catraca da homolog e spec do vigia)

Instância diferente do autor (entrega E3.2). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `b4403ea8..511ce53f`, três commits (Conventional Commits em português): `tests/mutantes/v048-vigia-rascunho.json` (M6 múltiplo vira simples), `tests/mutantes/v048-vigia-rascunho-3.json` (+M36), `tests/test_forge_vigia.py` (3 linhas), `changelog.d/v049-catraca-de-lista.md`. Código de produção: 0 linhas; dentro do teto H1.
- Guardas de rascunho em `bin/forge-vigia`: `:109` (leitura, `if not p["isDraft"] and reprovado(`) e `:85` (releitura, ` and not pr["isDraft"] \`); cada trecho `de` ocorre uma vez só no arquivo.

## Checklist
1. Pedido: troca o único `de` em lista da develop por trocas simples, sem tocar o leitor (`bin/forge-mutante`, no PR 1177). Nem mais, nem menos.
2. Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok; a `-3` passa a 7 mutantes (teto de 8 por spec nova); a principal fica em 16, o teto do validador.
3. Legível: `guarda` de cada mutante diz qual das duas condições ele derruba.
7. Força dos mutantes: antes, um mutante para as duas guardas juntas (uma cobria a outra). Agora, cada guarda tem o seu mutante e o seu teste: o `test_b3` exige que o rascunho na leitura não gere `head-mudou` (com o M6, o PR em rascunho vira candidato e a releitura o recusa com `head-mudou`, então morre); o `test_d2` ganha `{"isDraft": True}` na releitura (com o M36, a releitura aceita o rascunho e escreve, então morre). A troca das duas juntas continua morta pelo `test_b3` (escreve no rascunho). Mais forte que o múltiplo. A saída do `test_b1` da lista do M6 é correta: sozinho ele não mata a troca simples da leitura.
11/12. Sem teste de ausência nem falso de `git`/`gh` novo.
- Catraca da homolog: todas as specs de `tests/mutantes/` no head têm `de` e `para` em texto (varredura das specs: nenhuma em lista), então o `m["de"].encode` de `por_que_nao_cobre` na homolog não quebra mais; o `validar_spec` do `bin/forge-mutante` de `origin/homolog` aceita as duas specs mudadas (lista de problemas vazia).

## Verificações
- Mutantes (carga 5.06, abaixo de 8): `bin/forge-mutante --processos 1 --ids M6 tests/mutantes/v048-vigia-rascunho.json` → `M6 · morreu · bin/forge-vigia:109`; `--ids M36 tests/mutantes/v048-vigia-rascunho-3.json` → `M36 · morreu · bin/forge-vigia:85`.
- ci: 511ce53f3acebc3a650a312698bd42061319520f verde
- `gh pr checks 1181` rc=0 no head 511ce53f (runs 47294490357 e 47294490280, `headSha` conferido): suíte 10/10, instalação, verificações longas, teto de pulados e catraca verdes.

## Parecer
Aprovado. A troca do mutante múltiplo por dois simples tem força maior (cada guarda morta sozinha), os dois testes mudados apertam o ramo de falha de cada guarda, e a catraca da homolog lê as specs sem `de` em lista.

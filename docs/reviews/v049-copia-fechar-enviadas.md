---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: 32522593bed65d53042cbaed61f83696ae92835c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, o fechar dos atalhos soma o varrer --apagar --enviadas (PR #1513, COPIA-LEVE-DISCO C10b; revalidação E1.2358)

Revisor: instância do tech-lead diferente da autora e da 1.ª rodada (aprovada em `ebc7d349`, parecer em `19181a42`), em cópia própria (`forge-copia clone --revisao`), no Revisar-sha `32522593`. Revalidação (H3, `R-REVIEW`): li só o `forge-check parecer delta docs/reviews/v049-copia-fechar-enviadas.md`.

Delta lido: intervalo `ebc7d349..32522593`, no domínio `scripts/jarvis`, `scripts/jarvis-forge`, `tests/mutantes/v049-copia-fechar-enviadas-2.json`, `tests/test_jarvis_forge_limpeza.py` e `tests/test_jarvis_limpa_wt.py`; o código vem todo de `32522593` (volta E1.2349), o resto do intervalo são os três pareceres.

## Parecer
**Aprovado.** A volta corrige o que a segurança (sonda S1) e o QA (A2) reprovaram em `c90d2245`, sem mais.

- **Conta do teto em base 10** (`scripts/jarvis:133`, `scripts/jarvis-forge:132`): a validação (`^[0-9]{1,3}$` e `[ -lt 1 ]`, `[ -gt 300 ]`, que o `test` lê em decimal) deixa passar `080` e `010`; só a expansão aritmética os lia como octal (`080` dava erro e derrubava o fechar sob `set -e`; `010` virava 8 s). O `10#` resolve sem sinal possível, porque a regex já barra `-` e `+`. Procurei outros usos aritméticos de `teto_limpeza` nos dois scripts: não há; o `timeout` recebe o texto e lê `080` como 80 s.
- **Testes novos** (dois em cada arquivo): o de `080` prova o comportamento pela saída (rc do claude falso, uma sessão, as duas limpezas, sem aviso de corte), e o de `010` prova o valor pelo teto gravado do `--enviadas` (9 ou 10, não 7 ou 8). Os dois matam a troca de volta para a conta sem `10#`.
- **A1 da 1.ª rodada resolvido:** a sobra aceita no teto de 9 s passou a 5 a 7 s nos dois arquivos, com o motivo no comentário. O A2 da 1.ª rodada (sequência duplicada nos dois atalhos) segue recomendado, como cartão depois do merge.
- **Mutantes declarados:** duas entradas novas em `tests/mutantes/v049-copia-fechar-enviadas-2.json`, uma por linha de guarda mudada, cada uma com os dois testes do seu atalho.
- **Tamanho (H1):** 2 linhas de código, um comportamento só. **Commit:** um `fix(jarvis)` em português, com a origem da volta.

Ferramentas, citadas e não refeitas além do que o diff toca: `shellcheck scripts/jarvis scripts/jarvis-forge`, rc 0; `python3 -m unittest tests.test_jarvis_limpa_wt tests.test_jarvis_forge_limpeza` sem `PYTHONPATH`: `Ran 45 tests in 23.529s`, `OK`; `bin/forge-mutante` só nas duas entradas novas da spec `-2`: as duas morreram (guardas de `scripts/jarvis:133` e `scripts/jarvis-forge:132`). A segurança e o QA têm pareceres próprios (`R-SEGURANCA`).

- ci: 32522593bed65d53042cbaed61f83696ae92835c verde
`gh pr checks 1513` no head `32522593`: suíte 10/10, teto de pulados, instalação, bateria (passos, verificações longas, python 3.14), as três mutações das specs do diff e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.

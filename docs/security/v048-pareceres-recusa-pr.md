---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-recusa-pr
commit: cd4eadc7a21148819ff226a1858165e21896c860
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (C2A-RECOMENDADOS, E14.104)

1ª rodada completa no head `cd4eadc7` (base `0885e4f8`), 3 commits: `bin/forge_pareceres.py` (+3/-6), 1 teste, 1 spec de mutante nova e M6/M27 de specs antigas realinhados, 1 fragmento de changelog.

## Gatilhos
Gatilhos: controle do Forge (leitura dos status que alimentam o agregado `pareceres`, G2 do modelo `docs/security/ameacas/g2-parecer-status.md`).

## Resultado
- **Repositório lido é sempre o do `origin` (M18.1):** `bin/forge_pareceres.py:168` passa a ler por `statuses_de(raiz, repositorio_do_remoto(raiz), sha)`, que monta `--hostname <host> repos/<dono>/<repo>/commits/<sha>/statuses` a partir do `origin` (`bin/forge_pareceres.py:226-231`), em vez do `{owner}/{repo}` que o `gh` resolve (podia vir de `GH_REPO`, de `gh repo set-default` ou de um remoto `upstream`). Nenhum status de outro repositório entra no agregado. Teste: `Agregado.test_le_pela_leitura_unica_no_repositorio_do_origin`; mutante M1 (`tests/mutantes/v048-pareceres-recusa-pr.json`) morreu.
- **Falha fechada mantida (M19.1):** a guarda de páginas ilegíveis e o filtro de item que não é objeto vivem só em `statuses_de` (`bin/forge_pareceres.py:229-231`), com `--paginate --slurp` (todas as páginas). Testes `test_statuses_ilegiveis_recusam` e `test_item_que_nao_e_objeto_fica_de_fora`; M6 (`v0481-g2-1-publicar.json`) morreu em `:229`, M27 (`v0481-g2-1-publicar-5.json`) morreu em `:231` (por erro do teste, que conta como morto). As duas isenções da spec nova correspondem a trechos que saíram da base (`--cobertura` só as lista como isentas).
- **Nada muda para entradas válidas:** o agregado só roda depois de `pr_aberto` (`bin/forge_pareceres.py:137-156`), que recusa quando o PR resolvido pelo `gh` não tem a URL do `origin`; nos dois chamadores (`publicar`, `bin/forge_pareceres.py:343`, e `cmd_parecer_agregar` do `forge-check`, que grava sem chamar o agregado) o repositório do `gh` já é forçosamente o do `origin` quando a leitura acontece. Para entrada válida, a requisição é a mesma; a única diferença é `--hostname` explícito. `contas_aceitas` já chamava `repositorio_do_remoto`, então `origin` ilegível já recusava antes. O `sha` do caminho vem validado (`[0-9a-f]{40}` em `publicar`); os campos do `origin` passam por `REMOTO` (`bin/forge_pareceres.py:18`), sem `/` nem `:`.
- **Assimetria pré-existente, fora do delta e sem caminho de ataque:** as escritas (`gravar_status`, `bin/forge_pareceres.py:159-161`, e o comentário em `publicar`) seguem por `{owner}/{repo}`; estão protegidas pelo mesmo `pr_aberto` acima. Não é achado.
- Delta sem segredo (lido à mão; sem ferramenta de varredura no ambiente).

## Achados

## Sondas

## Provas
- `python3 -m unittest tests.test_forge_pareceres` no head: 157 testes, OK.
- `forge-mutante tests/mutantes/v048-pareceres-recusa-pr.json`: `M1 · morreu · bin/forge_pareceres.py:168`.
- `forge-mutante --ids M6 tests/mutantes/v0481-g2-1-publicar.json`: `M6 · morreu · bin/forge_pareceres.py:229`.
- `forge-mutante --ids M27 tests/mutantes/v0481-g2-1-publicar-5.json`: `M27 · morreu · bin/forge_pareceres.py:231`.
- `forge-mutante --cobertura --base 0885e4f8`: só specs editadas e as duas isenções declaradas.
- ci: cd4eadc7a21148819ff226a1858165e21896c860 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredores de segredo, SAST, dependências e workflows ausentes do PATH (lacuna de ambiente; o delta não toca dependência nem workflow).

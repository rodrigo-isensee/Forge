---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-classe-t-contra-ci
commit: 3425d65e5362c5cd182c13f43c3897c9cb75ff09
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1209, E1.496)

Escopo: `bin/forge-check` (`tres_da_catraca`, `BASE_SEM_PREFIXO`, o parâmetro `tres` de `pareceres_exigidos` e as chamadas em `cmd_classe` e `exigidos_do_pr`), `bin/forge-testes` (mapa `FORGE_CHECK`), `tests/apoio_volta_unica.py` (teto do corpus), `tests/test_classe_tres_pareceres.py`, `tests/mutantes/v049-classe-t-contra-ci.json`, as 10 fixtures de `tests/hooks/parecer/`, `tests/test_fechar_forge_check_real.py`, `tests/test_pr_hook_rapido.py` e o fragmento do changelog, de `2191ba45` a `3425d65e`.

## Gatilhos
Gatilhos: controle do Forge que decide os pareceres exigidos (classe, `forge-check pr` e herdeiros), teto de custo do corpus dos hooks (rótulo afrouxa-regra).

Afrouxa: sim, só o teto de custo do corpus (`tests/apoio_volta_unica.py:297`): 6048 → 6816 subprocessos (+12,7%) e 6725773 → 7150166 passos (+6,3%), autorizado pela DECISÃO DO DONO de 2026-12-05 10:34 (1a) no pedido v049. Nenhum parecer deixa de ser exigido; a regra de pareceres fica mais estrita.

- ci: 3425d65e5362c5cd182c13f43c3897c9cb75ff09 verde
- CI run 47527444911 (suíte 1 a 10, baterias, instalação e teto de pulados) verde; catraca run 47527529100 verde. As rodadas da catraca do run 47527444861 caíram no passo "Rodada mais nova no mesmo head decide" ("há 1 rodada(s) mais nova(s) da catraca neste head"), não na conferência dos pareceres: o check de mesmo nome mais novo no mesmo head é o que vale, e esse vermelho antigo não segura o merge. O head da branch já andou (commits só de parecer); o merge confere a catraca do head final.

## Conferência
- Nada some: `pareceres_exigidos` (`bin/forge-check:1284`) devolve a união da classe, do devops, do gatilho de segurança e de `tres`, filtrada por `ORDEM_DOS_PARECERES`, que contém os três nomes de `TRES_PARECERES` (`tests/catraca.py:2433`). A sonda abaixo afirma, para cada base e cada classe T, N e C, que os pareceres da classe continuam contidos no resultado. `gatilhos_de_seguranca or gatilho_dos_tres` (`:1354`, `:2098`) só preenche o motivo quando a lista está vazia, como a catraca faz (`tests/catraca.py:2447`).
- Base forjada: `tres_da_catraca` (`:1294`) só tira os três quando a base, sem um único prefixo inicial `refs/remotes/origin/`, `refs/heads/` ou `origin/` (`:1291`, ancorado), é literalmente `homolog` ou `main`. Qualquer outra forma cai nos três (falha fechada). Sonda local `tres_da_catraca(raiz, base)` no head: `develop`, `origin/develop`, `refs/remotes/origin/develop`, sha da base, `""` e `None` dão os três; `upstream/main`, `remotes/origin/main`, `origin/origin/main`, `Main`, `main `, ` main`, `main~0`, `main^{}`, `refs/heads/origin/main`, `origin/refs/heads/main`, `main\n`, `x/main`, `feature/main`, `../main` e `@{u}` também dão os três; só `main`, `origin/main`, `refs/heads/main`, `refs/remotes/origin/main` e `homolog` ficam com a classe, que é a regra da catraca na promoção.
- Quem decide continua sendo a catraca do CI: ela compara o nome cru da base do PR (`tests/catraca.py:2456`) e envolve o `exigidos_do_pr` com `exigir_os_tres`, que agora fica idempotente. Uma `--base main` passada à mão no clone só muda a indicação local, o mesmo que antes do PR (a classe só); o merge continua precisando dos três na catraca. Sem regressão; `.forge/versao` num clone do Forge ou catraca que não carrega dá `()` só localmente, e no segundo caso a classe já vira C (com os três).
- Teto e hook mais lento: o teto é a medida, com ruído 0 (`tests/apoio_volta_unica.py:300`) e comparação `>` (`:365`), sem folga. Sonda do corpus nesta máquina (interpretador 3.14, tmp a 2 níveis): 6816 subprocessos em `3425d65e` e em `7be21855`, iguais ao teto; os passos (7178058 aqui) são iguais nos dois heads, logo as fixtures do último commit não mudaram o custo, e a medida de 3.12 feita em `f8bfd2b7` vale para o head (parte 3/10 do CI verde). Um subprocesso a mais ou um passo a mais no interpretador da medida dá vermelho. A folga até os +6,7% autorizados (7176400) não foi usada. Os prazos por hook (`test_pr_hook_prazo`, `test_pr_hook_rapido`) seguem fora deste teto, sem mudança de valor.
- Testes afetados no head `3425d65e`: `tests.test_classe_tres_pareceres`, `tests.test_hooks_volta_corpus` e `tests.test_fechar_forge_check_real`, 49 testes, OK. Mutantes não rodados nesta máquina (brief).

## Achados

## Sondas

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum (o teto mais alto é decisão do dono, não risco de segurança). Ferramentas: leitura do diff, sonda de bases sobre `tres_da_catraca` e `pareceres_exigidos`, sonda do contador do corpus e os testes afetados; sem varredura de segredo, pois o diff não traz configuração nem credencial.

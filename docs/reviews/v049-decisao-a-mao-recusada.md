---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 9fae41781cd217ece20a54079396224eb7bf2d07
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2671, PR 1579)

## Achados
- A1 (recomendado) hooks/conformidade.py:1834 · `edicoes_em_ordem` usa `str.replace`: com `old_string` que não está no arquivo, o depois fica igual ao antes e a decisão do `new_string` passa (rc=0). Se o Edit aplicar por casamento não literal (aspas), fura. Sugestão: `old_string` ausente vale None (cai nas strings).

## Sondas

## Parecer
Aprovado no head `9fae4178`, primeira rodada. afrouxamento real: não.

**Escopo (E1.2657, cartão DECISAO-A-MAO-RECUSADA-NA-HORA).** `hooks/conformidade.py` ganha `acrescenta_decisao` (Write, Edit, MultiEdit e NotebookEdit no pedido, pelo multiconjunto do arquivo inteiro antes e depois das edições em ordem, com a recusa marcada `trava=TRAVA`), `linhas_de_decisao` com `ABRE_A_DECISAO` e `FRASE_DO_DONO` iguais às do leitor (`bin/forge-check`), `link_duro_protegido` (A9) e o `edicoes_em_ordem` extraído do `remove_linha_protegida`, sem mudar o comportamento dele. Código de produção: 68 linhas a mais e 10 a menos no hook, mais 2 no `bin/forge-testes`, dentro do teto do H1; um comportamento só.

**Afrouxamento real: não.** O `linhas_protegidas` passa a ser a união (o máximo por linha) com as linhas de decisão do leitor, um superconjunto do que era: a remoção e o Bash (`historico_pelo_bash`) só ficam mais estritos (o `test_remocao_e_bash_usam_o_mesmo_predicado` prova `1. DECISÃO…` e `_DECISÃO…`). A edição que o hook não lê continua recusada na remoção: `edicoes_em_ordem` dá None, `linhas_protegidas(None)` é vazio e as protegidas de hoje faltam. A fixture `cpb-jarvis-edit-pedidos-libera` troca `DECISÃO DO DONO #` por `nota do jarvis #`: o caso testa o caminho da pasta de controle, e o texto antigo agora é, com razão, uma decisão nova recusada. As specs `v048-historico-sem-remover-selo*.json` só reapontam o `de:` para o texto novo (HS-M11, HS-M13), e o HS-M5 troca o retorno da guarda, que ficou equivalente com as edições num lugar só (commit e45e932e). Nenhum item de `invariantes` sai.

**Ataques A1-A11 contra os testes** (`tests/test_decisao_a_mao_recusada.py`, nas duas sessões, projeto e pasta de controle): A1, A2, A3 (inclusive montada em duas edições e com edição ilegível), A4 (S4 e S5, e o pedido ilegível pelas strings), A5, A6 (fixtures numerada, sublinhado, `\u2028`, histórico com data, e o gerador marcador × data × separador × fim que exige `hook == leitor` e a recusa no Edit, com mais de 500 decisões vistas), A7 (cada abuso também na forma `-controle`, código 2), A8, A9 (caminho torto, link de pasta, link duro), A10 e A11 (Write de 1 MB em menos de 0,5 s, e a medida do corpus). **Fluxos legítimos L1-L8:** L2 a L8 têm caso `libera` nas duas sessões; o L1 (`forge-check anotar` pelo Bash) roda só no projeto, sem efeito aqui, já que o Bash não passa pelo `arquivo()`. A mensagem da recusa traz o caminho do `anotar` (R-DECISAO), conferida em cada abuso. As lacunas de teste do link duro sem linha protegida e do `~` no caminho são do parecer do QA (A1 e A2 dele) e não as repito. Rodado nesta revisão: `python3 -m unittest tests.test_decisao_a_mao_recusada`, OK no head.

**Mutantes.** As três specs `tests/mutantes/v049-decisao-a-mao-recusada*.json` (DM-M1 a DM-M23) cobrem os seis mutantes que o modelo de ameaças pede: só as strings (DM-M11), sem trava (DM-M15), regex própria e `split("\n")` (DM-M5, DM-M2), conjunto no lugar do multiconjunto (DM-M4), frase em qualquer posição (DM-M3) e a regra fora do pedido (DM-M9). Um mutante por guarda mudada. A morte deles vem dos jobs `mutação (specs do diff)` do CI, não refeita aqui.

**Arquivos fora da lista do brief** (aceitos pelo Jarvis): `bin/forge-testes` põe o teste novo em FORGE_CHECK e RODAM_OS_HOOKS (ele carrega o `bin/forge-check` e roda o hook), `docs/hooks-fixtures.md` registra o prefixo `m1d-*` e `tests/test_hooks.py` tira do `de_escrita` as fixtures com a frase, que dependem do arquivo de hoje. A medida do corpus (`tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`): +1084 passos do interpretador, medidos no CI (run 50159816985, parte 7/10), com os subprocessos iguais (6816). Soma +0,380% sobre 7150166, dentro da alçada de custo dos hooks até +0,5% das ordens do dono. Conferi a conta: 7177811 - 460 = 7177351 = 7176267 + 1084.

**A1, explicação.** O hook modela o Edit como `str.replace` literal. A sonda roda o hook com a montagem do próprio teste (`dados`/`na_sessao_do_forge`): (a) o pedido com `“manter o selo”` (aspas curvas) e um Edit `old_string: "\"manter o selo\""` (retas) → `new_string` com a decisão nova: rc=0 no projeto e na pasta de controle; (b) um `old_string` que não existe no pedido: rc=0; (c) um MultiEdit com a 2.ª edição assim: rc=0. Hoje o Edit da ferramenta recusa o `old_string` que não acha (`String to replace not found in file.`), por isso não registro gatilho provado. Mas o hook decide sobre um efeito que ele supõe, e não sobre as strings. A correção é pequena e não mexe nos L: em `edicoes_em_ordem`, `velho not in depois` retorna None, e o `acrescenta_decisao` cai na comparação das strings, que só vale quando a edição não se aplicaria. Vira cartão depois do merge, se não entrar na volta do QA.

**CI.** O run do `9fae4178` foi cancelado pelo envio dos pareceres de devops (ded1a2d8) e de QA (129162dd). O descendente só tem `docs/devops/` e `docs/qa/`. `gh pr checks 1579` no `129162dd`: suíte 10/10, teto de pulados, bateria (passos, verificações longas, python 3.14), instalação, mutação (lista e as 5 specs do diff), árvore provada e `catraca (conferência)` verdes; fora da prova só `bateria`, `bateria (pareceres)` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo (G3.7).

- ci: 9fae41781cd217ece20a54079396224eb7bf2d07 verde via 129162dd44cd61ab5695d328b18909c936ee3e8c

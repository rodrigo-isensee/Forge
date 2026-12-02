---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-lista-da-main
commit: bad5e9df7048c42278b947ecaf5f7fb967b84d15
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-rotulo-lista-da-main, #1123, E14.1287)

Revalidação da volta 1 (E14.1274) no head bad5e9df. A 1.ª rodada (fbb3cb8f, E14.1268) aprovou com o A1 recomendado (número de issue dá 404); esta rodada lê só o delta.

- delta lido: `forge-check parecer delta docs/reviews/v048-rotulo-lista-da-main.md`, intervalo fbb3cb8f..bad5e9df sem o que veio da develop: `bin/forge-fechar`, `changelog.d/v048-rotulo-lista-da-main.md`, `tests/apoio_volta_unica.py`, `tests/catraca.py`, `tests/mutantes/v048-rotulo-lista-da-main.json`, `-4.json`, `-5.json`, `-6.json`, `tests/provas/v0479-corpus-custo.md`, `tests/test_catraca.py`, `tests/test_fechar_corte.py`. Commits da volta: 88e8626b (fix) e 6862a9ad (mutantes), mais o merge da develop em 89858b87.
- ci: bad5e9df7048c42278b947ecaf5f7fb967b84d15 verde
- `gh pr checks 1123`: runs 46825234151 (CI) e 46825234309 (Catraca), os dois com `headSha` bad5e9df e `completed success`; suíte 1/10 a 10/10, verificações longas, passos, python 3.14, instalação e teto de pulados em `pass`.

## Pontos que o brief pediu
1. **A1 do review (número de issue).** O `#n` que `fonte.pull` não devolve passa por `eh_issue` (`tests/catraca.py:1755`), que lê `/issues/<n>` e diz issue só sem a chave `pull_request`; com `True`, sai `lista da main: #<n> é issue, não PR; fica fora da lista` (`:1966`) e a lista segue. Falha da API (`None`) ou PR que a API de PRs não acha caem na falta `incompleta (... rode de novo ou confira se o número é de PR)`, falha fechada. `test_numero_de_issue_sai_com_mensagem` cobre os dois ramos e `test_fonte_github_rotulados_e_issue` a leitura real. Resolvido.
2. **Comentário HTML (A1 da segurança).** `COMENTARIO_DO_CORPO` (`:1919`) tira `<!--...-->` e também o `<!--` sem fecho até o fim do corpo, antes do `ITEM_DA_LISTA`; o teste prova a linha dentro do comentário, o comentário aberto e o aberto no início do corpo, e que comentários fechados em volta não afetam a linha válida.
3. **Rotulados pela API (A2).** `FonteGithub.rotulados` (`:1750`) busca as issues fechadas com o rótulo desde o commit mais antigo de base..head, filtra as que têm `pull_request`, e usa o `api_com_teto`: passou de `TETO_PAGINAS` ou a API falhou, `None` vira `incompleta (a API não devolveu os PRs com o rótulo ...)` (`:1955`). Os candidatos (assuntos mais API) contam no `LIMITE_DA_LEVA`. O `since` pelo `%ct` mais antigo é conservador: o merge commit de cada item é posterior a ele, e o PR foi atualizado no merge.
4. **Rótulo presente no merge (A3).** `rotulado_no_merge` (`:1928`) vale o último `labeled`/`unlabeled` até `merged_at`, ou o rótulo atual; sem eventos, `incompleta` com o número. O teste cobre tirado depois do merge (exigido), posto depois e presente (exigido), posto e tirado antes (fora) e eventos ausentes.
5. **Título filtrado (A4).** `bin/forge-fechar:1812` zera o motivo com `<`, `>` ou crase, e a linha cai no preenchimento à mão; o teste do corte prova os três caracteres e que o corpo não leva `<!--`. Do lado da catraca, `test_titulo_com_comentario_aberto_esconde_e_barra` barra o corpo editado à mão com `<!--` no motivo.
6. **Lacuna registrada nos riscos.** O rótulo tirado depois do merge de um PR sem `#n` no assunto não é visto: a busca lê o rótulo atual e o assunto não traz o número. Sem gatilho hoje: os 400 últimos assuntos de primeiro pai da develop trazem `#n` (o `forge-fechar` mescla com o assunto padrão do GitHub), e tirar o rótulo pede escrita no repositório. Fica como A2 recomendado, para cartão.
7. **Mutantes M20 a M36.** Rodados por mim no head com `bin/forge-mutante` nas specs `-4`, `-5` e `-6`: 17 de 17 morreram (M20 a M33 e M35, M36 em `tests/catraca.py`; M34 em `bin/forge-fechar:1812`). A isenção do `self.dados.get("pulls") or {}` é só mais estrita (a falta vira rc 1), aceita. O realinhamento de M3, M4, M6, M7 e M8 acompanha a troca de `rotulado_da_versao` por `da_versao` sem afrouxar o ramo de falha.
8. **Teto do corpus em 6720040.** A develop em 89858b87 tem 6719848 (`git show 89858b87:tests/apoio_volta_unica.py`); 6719848 + 192 (+96 da entrega, +96 da volta) = 6720040, igual à medida da máquina do autor com a develop mesclada e ao CI verde no head. Decisão do time, +0,003%, registrada no comentário e em `tests/provas/v0479-corpus-custo.md`.

## Checklist (leitura, só o delta)
1. Escopo: as cinco correções pedidas (A1 do review, A1 a A4 da segurança) e nada além.
3. Legibilidade: `rotulado_da_versao` dividida em `da_versao` e `rotulado_no_merge`, um propósito cada; os eventos só são lidos para o PR da versão fora da lista.
7. Testes afetados, rodados por mim: `tests.test_catraca.ListaDaMain`, `tests.test_catraca.RotuladosDaLeva` e `tests.test_fechar_corte.Corte`, 60 testes OK.
9. Commits: fix e mutantes separados, em português; o merge da develop veio para recalibrar o teto depois do #1128 (dependência, R-FLUXO).

## Achados
- A2 (recomendado) tests/catraca.py:1750 · O rótulo tirado depois do merge de um PR sem `#n` no assunto escapa: a busca lê o rótulo atual. Sem gatilho (400 de 400 assuntos da develop com `#n`). Cartão: buscar também os eventos `unlabeled` do intervalo.

## Parecer
Aprovado. O A1 da 1.ª rodada está resolvido com mensagem e saída, os quatro pontos da segurança têm código e teste de comportamento com falha fechada, os 17 mutantes novos morreram e o teto segue a conta da develop mais 192. O A2 é recomendado e vira cartão depois do merge.

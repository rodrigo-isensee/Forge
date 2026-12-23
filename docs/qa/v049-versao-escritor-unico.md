---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: 5343647b2ccdf3774dff51b230d6e15bd21baa72
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 guarda do escritor único no `bin/forge-changelog` (PR 1646, PR-1c1, ataque V1.1a)

- ci: 5343647b2ccdf3774dff51b230d6e15bd21baa72 verde via 3005fcae76662c8ef4ed2cd2a16d9b1f7b7c147a
(1.ª rodada) `gh pr checks 1646` no head c36abd19 (o run 50909781935 é desse sha): suíte 3.12 partes 1 a 10, mutação das specs do diff (as três do pedido, mais as duas editadas), instalação, teto de pulados, catraca e conferência: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

afrouxamento real: não. O diff só acrescenta recusas (`Guarda:` em fragmento, em `[Não publicado]`, no `conferir` e no `--anexar`) e a flag `--sem-guarda`, que sem a flag não muda nada.

## Critério → teste → resultado
Sem especificação de UX (controle do Forge). Obrigações do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1c1 (item E1.3219 do pedido), da lista de ataques V1.1a.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem a flag a linha nunca sai | `SemGuarda.test_sem_a_flag_a_linha_nunca_sai` | release comum | passou; passa na base (é o comportamento que não pode mudar) |
| Com a flag, a linha sai uma vez, logo depois do cabeçalho | `SemGuarda.test_com_a_flag_e_diff_so_em_docs_grava_a_linha_logo_depois_do_cabecalho` | posição fixa; contagem 1 | passou; vermelho na base (asserção) |
| Fragmento com `Guarda:` (item e continuação indentada) recusado | `FonteHumanaRecusada.test_fragmento_com_a_linha_e_recusado`, `..._so_na_continuacao_e_recusado` | continuação com espaço (V1.1a) | passou; vermelho na base; changelog intacto |
| `[Não publicado]` com a linha recusado na release | `FonteHumanaRecusada.test_nao_publicado_com_a_linha_e_recusado` | texto antigo (`antigas`) | passou; vermelho na base |
| `--anexar` recusa fragmento com a linha e recusa a flag | `FonteHumanaRecusada.test_anexar_recusa_fragmento_com_a_linha`, `test_anexar_recusa_a_flag` | reabrir versão | passou; vermelho na base |
| `conferir` (CI do PR) reprova fragmento novo e `[Não publicado]` com a linha | `Conferir.test_fragmento_novo_com_a_linha_na_continuacao_reprova`, `test_nao_publicado_com_a_linha_reprova`; o controle `test_fragmento_novo_sem_a_linha_passa` | validação antes do atalho de parecer | passou; os dois de reprova com vermelho na base |
| `--sem-guarda` recusa o diff que toca guarda desde a maior tag `v` anterior, sem gravar nada | `SemGuarda.test_com_a_flag_e_diff_em_hooks_recusa`, `test_tag_maior_que_a_versao_nova_nao_e_a_anterior`, `test_tag_fora_da_forma_nao_conta`, `test_sem_tag_anterior_recusa` | tag maior que a versão nova, tag fora da forma, sem tag (falha fechada) | passou; vermelho na base |
| `sem-guarda-cabe`: rc 1 para cada um dos 6 caminhos de guarda, rc 0 fora deles | `SemGuardaCabe.test_rc_1_para_cada_caminho_de_guarda`, `test_rc_0_fora_dos_caminhos_de_guarda`, `test_diff_desde_tag_antes_de_hooks_da_rc_1` | cada prefixo; vizinhos (`agents/`, `skills/`, `tests/`, `templates/projeto/`) | passou; vermelho na base |
| O MAPA roda `test_changelog_guarda` ao mudar o `bin/forge-changelog` | linha do MAPA em `bin/forge-testes` (e `tests/test_testes_tocados.py`) | teste novo fora do afetados | passou (lida no diff; CI verde) |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 477548e93f4a9d0f53cf3dabe0601f1dac579726 --modulos test_changelog_guarda`): saída 0, `vermelho: base=477548e93f4a head=c36abd19e7a3`, `contagem: não prova (passa na base)=2; prova (asserção)=15`. Os 2 que passam na base são os controles (sem a flag e fragmento limpo).
- Mutação à mão, os três specs do pedido numa rodada (`bin/forge-mutante tests/mutantes/v049-versao-escritor-unico.json tests/mutantes/v049-versao-escritor-unico-2.json tests/mutantes/v049-versao-escritor-unico-3.json`): 18 mutantes, todos `morreu`, nenhum sobrevivente, nenhum sem veredito. Guardas mortas incluem `bin/forge-changelog:34`, `:51`, `:57`, `:210`, `:216-218`, `:224`, `:226`, `:235`, `:240`, `:269`, `:283`, `:285`, `:416`, `:418`, `:420`.
- Cobertura (`bin/forge-mutante --cobertura --base 477548e93f4a9d0f53cf3dabe0601f1dac579726`): todas as condições Python mudadas aparecem como `coberta`; a lista só acrescenta "spec editada" para `lote-s1-scripts.json` e `v047-changelog-anexar.json`, cujo diff é deslocamento de linha (4 e 2 linhas), conferido. Linha de guarda mudada sem mutante: nenhuma.
- Sondas de abuso fora do teste do autor (cópias descartáveis em `$TMPDIR`): `Guarda : não`, `Guarda:não`, `**Guarda:** não` na continuação: recusadas. `GUARDA: não`, `Guarda：não` (dois-pontos de largura total) e `Gu`+espaço de largura zero+`arda: não`: passam para o `CHANGELOG.md` na continuação do item; `guarda: não` (minúscula) também passa. Nenhuma delas vai para a 1.ª linha depois do cabeçalho (o escritor só grava ali), então o furo V1.1a (marca em posição fixa) segue fechado; o risco é só de um leitor futuro que case sem posição e sem caixa (A1).
- Janela de carga: `/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); `cpu.stat` `usage_usec` 34058501351 no início e 34104065909 no fim da rodada local (mutação e vermelho, cerca de 4 min); `load1/nproc` 0.00 pelo `forge-mutante`, que seguiu sem a vez do semáforo. Só afetados e mutantes rodaram; a suíte foi lida do CI.
- Acessibilidade e E2E de navegador: não se aplicam (sem tela).

## Revalidação (volta 1, delta c36abd19..f16b22c6)
O run do f16b22c foi cancelado pelo envio dos pareceres de review e segurança (94cc596, diff só nos pareceres de review e de segurança, G3.7). `gh pr checks 1646` no 94cc596: 30 checks verdes, incluindo as 10 partes da suíte 3.12, instalação 3.14 e o job de mutação de cada spec do diff (`-2` a `-5`, a base, `lote-s1-scripts`, `v047-changelog-anexar`); só `bateria (espera parecer)` pendente, que espera este parecer. A mutação foi lida do CI (o `forge-mutante` local recusou: carga 1.00 sobre o teto 0.75, nada executado).

| Item do delta | Prova | Resultado |
|---|---|---|
| A1 (marca em qualquer caixa, NFKC, invisível) | `GrafiasDaMarca.test_grafias_recusadas_no_fragmento`; sonda minha de `tem_marca` | `GUARDA:`, `guarda：`, `Gu`+U+200B+`arda:`, largura total, NBSP antes dos dois-pontos, U+00AD e `﹕` (small colon): recusados; `Guardas:` não casa (correto). Resta U+2236 (razão), que NFKC não mapeia: ver A3 |
| 8 testes novos (17 para 25) | `python3 -I -m unittest discover -s tests -p test_changelog_guarda.py`: `Ran 25 tests ... OK` | passou; `ConferirMarcaNoChangelog` (S1: linha sob versão fechada em PR comum, topo, sem changelog, marca exata do release, marca fora do lugar em PR de release) e `AnexarEntradaSemGuarda` (S2: fragmento de PR que toca `bin/` recusado; só docs anexa) |
| Mutantes novos (15 nas specs `-3`, `-4`, `-5`; a base editada) | jobs `mutação (specs do diff)` do CI no 94cc596, todos pass | mortos; a numeração das specs pula um id, sem efeito |
| `Conferir.test_nao_publicado_com_a_linha_reprova` ajustado | roda nos 25 e na suíte do CI | passou; coerente com `conferir_marcas_novas` (a recusa vale em qualquer seção) |

Vermelho antes do verde do delta: não rerrodado por mim; os mutantes do CI provam a queda dos testes novos. Janela de carga: não medida (só o teste de 25 casos, 3 s, e a sonda).

## Revalidação (volta 2, delta f16b22c6..60a7ac94)
`forge-check parecer delta` lista `bin/forge-changelog`, `tests/test_changelog_guarda.py` e a spec nova `tests/mutantes/v049-versao-escritor-unico-6.json`. `gh pr checks 1646` no 60a7ac9: tudo verde, incluindo `bateria (pareceres)`, `catraca` e os 8 jobs `mutação (specs do diff)` (o da spec `-6` entre eles); só `bateria (espera parecer)` pendente, que espera este parecer. O `forge-mutante` local recusou (carga 1.00 sobre o teto 0.75, nada executado); a mutação vale pelo job do CI no mesmo sha.

| Item do delta | Prova | Resultado |
|---|---|---|
| A3 da volta 1: U+2236 e U+A789 | `GrafiasDaMarca.test_grafias_recusadas_no_fragmento` (2 grafias novas); mutante da troca de dois-pontos na spec `-6` | passou; o mutante morre no CI |
| Seg A3: bump manual com `Guarda: não` e diff em `bin/` reprova | `test_bump_manual_com_marca_e_diff_em_bin_reprova`; mutante do `conferir_sem_guarda` na spec `-6` | passou; mensagem "desde v0.1.0 a release toca caminho de guarda (bin/x)"; o mutante morre |
| Controle: bump manual sem a marca e diff em `bin/` passa | `test_bump_manual_sem_marca_e_diff_em_bin_passa` | passou (a recusa é só da marca) |
| Versão do PR fora de X.Y.Z (`0.2.0-rc`) com a marca reprova | `test_marca_com_versao_do_pr_fora_de_x_y_z_reprova`; mutante do `fullmatch` na spec `-6` | passou; o mutante morre |

`python3 -I -m unittest discover -s tests -p test_changelog_guarda.py`: `Ran 28 tests ... OK` (4 s). Vermelho antes do verde: não rerrodado por mim; os mutantes da spec `-6` no CI provam a queda dos testes novos. Janela de carga: não medida (só os 28 casos e a sonda). Linhas de guarda novas no diff (tabela `DOIS_PONTOS_PARECIDOS`, `conferir_sem_guarda`, `fullmatch`): uma por mutante da spec `-6`, nenhuma sem mutante.

Sonda minha de `tem_marca` com `Guarda` + um caractere + ` não`: U+2236, U+A789, U+02D0, U+0589, U+05C3, U+0703, U+0704 e `:` recusados; `Guardas:` não casa. U+FE30 passa (A4).

## Revalidação (volta 3, delta 60a7ac94..316da9a2)
`forge-check parecer delta` lista `bin/forge-changelog`, `tests/test_changelog_guarda.py` e a spec `tests/mutantes/v049-versao-escritor-unico-6.json`. `gh pr checks 1646` no 316da9a (run 50935766512, headSha conferido): tudo verde, incluindo `bateria (pareceres)`, `catraca`, `catraca (conferência)` e os 8 jobs `mutação (specs do diff)` (o da spec `-6` entre eles); só `bateria (espera parecer)` pendente, que espera este parecer. A mutação vale pelo job do CI no mesmo sha (o `forge-mutante` local não foi rodado).

| Item do delta | Prova | Resultado |
|---|---|---|
| `tag_anterior` só com tags alcançáveis de origin/main (Seg A4) | `ConferirMarcaNoChangelog.test_tag_forjada_no_commit_do_pr_nao_e_a_anterior`: tag `v0.1.9` num commit do PR que toca `bin/x`; a anterior segue `v0.1.0` e a release reprova (rc 1, "desde v0.1.0 a release toca caminho de guarda (bin/x)") | passou |
| Falha fechada sem origin/main | `test_sem_origin_main_falha_fechada`: rc 2 e "origin/main" no stderr | passou |
| Mutante novo da spec `-6` (guarda `--merged origin/main`: trocar por `git tag --list v*`) | declara os dois testes novos como os que devem cair; job do CI no 316da9a | passou; morreu |
| Ajuste de origin/main nos testes da tag maior que a versão e da tag fora da forma | conferido no diff: só linhas acrescentadas (`update-ref refs/remotes/origin/main HEAD`), nenhuma removida; nenhuma asserção, tag ou mensagem alterada | teste não enfraquecido: a ref deixa a tag alcançável, de modo que só a forma ou a ordem a exclui, que é o que os dois testes provam |
| Base comum dos testes | `Base.setUp` cria `origin/main` no commit da tag `v0.1.0` | coerente com as tags reais, alcançáveis da main |

`python3 -I -m unittest discover -s tests -p test_changelog_guarda.py`: `Ran 30 tests ... OK` (12 s). O brief fala em 32 testes; o arquivo tem 30 (`grep -c "def test_"` dá 30: os 28 da volta 2 mais os 2 novos); a diferença é de contagem no brief, sem teste perdido (nenhum removido no diff). Vermelho antes do verde: não rerrodado por mim; o mutante da spec `-6` no CI prova a queda dos dois testes novos. Janela de carga: não medida (só os 30 casos). Linha de guarda nova no diff (`--merged origin/main`): um mutante, nenhuma sem mutante.

## Revalidação (volta 4, delta 316da9a2..5343647b)
`forge-check parecer delta` lista `bin/forge-changelog`, `tests/test_changelog_guarda.py` e a spec `tests/mutantes/v049-versao-escritor-unico-6.json`. O run 50943003631 é do 3005fcae7 (descendente do 5343647b, diff só em docs/security/ e docs/reviews/, G3.7): `gh pr checks 1646` com tudo verde, incluindo `bateria (pareceres)`, `catraca` e os 8 jobs `mutação (specs do diff)` (o da spec `-6` entre eles); só `bateria (espera parecer)` pendente, que espera este parecer. A mutação vale pelo job do CI no mesmo sha (o `forge-mutante` local não foi rodado).

| Item do delta | Prova | Resultado |
|---|---|---|
| `MAIN_REMOTA = "refs/remotes/origin/main"` usada em `tag_anterior` | diff conferido: só troca o argumento de `--merged`; o resto da função igual | passou |
| Tag chamada `origin/main` não toma o lugar do remoto | `test_tag_chamada_origin_main_nao_toma_o_lugar_do_remoto` | passou |
| Branch chamada `origin/main` idem | `test_branch_chamada_origin_main_nao_toma_o_lugar_do_remoto` | passou (rc 1, "desde v0.1.0 a release toca caminho de guarda (bin/x)") |
| Mutante M45 (constante para `origin/main`) | spec `-6`, alvos os dois testes novos; M44 ajustado ao novo `de` | job do CI no mesmo sha: pass; morreu |

`python3 -I -m unittest discover -s tests -p test_changelog_guarda.py`: `Ran 32 tests ... OK` (17 s). Vermelho antes do verde: não rerrodado por mim; o M45 no CI prova a queda dos dois testes novos. Janela de carga: não medida (só os 32 casos). Linha de guarda nova no diff (`MAIN_REMOTA`): um mutante (M45), nenhuma sem mutante. Sem achado novo; A2 e A4 seguem como acima.

## Achados
- A2 (recomendado) bin/forge-changelog:1 · mantido: o teto de 150 linhas do cartão passou; confirmar com o tech-lead que o teto era só do código.
- A4 (recomendado) bin/forge-changelog:59 · U+FE30 está na tabela de troca, mas o NFKC da linha 58 já o leva a `..` (U+2025), então a troca não o alcança e `Guarda︰ não` passa; o teste cobre só 2 das 8 grafias novas. Mesmo risco do A3 (só leitor sem posição fixa): tirar da tabela ou tratar `..`.

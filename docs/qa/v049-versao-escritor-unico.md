---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: f16b22c6033d8eff6016b93f355f5984300175ce
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 guarda do escritor único no `bin/forge-changelog` (PR 1646, PR-1c1, ataque V1.1a)

- ci: f16b22c6033d8eff6016b93f355f5984300175ce verde via 94cc5966dd84515f9a1561a22b89166021fe98b6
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

## Achados
- A2 (recomendado) bin/forge-changelog:1 · mantido da 1.ª rodada: o teto de 150 linhas do cartão passou (o script cresceu mais 53 linhas na volta); confirmar com o tech-lead que o teto era só do código.
- A3 (recomendado) bin/forge-changelog:55 · `tem_marca` não casa `Guarda∶` (U+2236, razão) nem `Guarda꞉` (U+A789): NFKC não os mapeia para `:`. Só alcança um leitor sem posição fixa; vale incluir no padrão ou aceitar o risco. O A1 da 1.ª rodada está resolvido.

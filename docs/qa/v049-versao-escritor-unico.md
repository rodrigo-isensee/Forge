---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: c36abd19e7a3e45fd38957f4a6094301bd0cc920
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 guarda do escritor único no `bin/forge-changelog` (PR 1646, PR-1c1, ataque V1.1a)

- ci: c36abd19e7a3e45fd38957f4a6094301bd0cc920 verde
`gh pr checks 1646` no head c36abd19 (o run 50909781935 é desse sha): suíte 3.12 partes 1 a 10, mutação das specs do diff (as três do pedido, mais as duas editadas), instalação, teto de pulados, catraca e conferência: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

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

## Achados
- A1 (recomendado) bin/forge-changelog:36 · `MARCA_DE_GUARDA = re.compile(r"Guarda\s*:")` não casa `guarda:`, `GUARDA:` nem dois-pontos de largura total: passam na continuação de um item. Fica fora da posição fixa; vale apertar (`re.I`, `[:：]`) antes do PR-1e2, se o leitor casar sem posição.
- A2 (recomendado) bin/forge-changelog:1 · o cartão pede "até 150 linhas"; o diff do `bin/forge-changelog` mais o teste novo soma 264 linhas inseridas. Os mutantes e o MAPA ficam fora da conta; confirme com o tech-lead se o teto era só do código.

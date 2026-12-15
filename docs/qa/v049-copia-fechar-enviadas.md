---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: ebc7d3499fe9fb3a9d06514ebd1c85b655211eb2
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, o fechar dos atalhos soma o varrer --apagar --enviadas (PR #1513, COPIA-LEVE-DISCO C10b; E1.2346)

Passada única, 1.ª rodada, no Revisar-sha `ebc7d349`, em cópia própria (`forge-copia clone --revisao`), em paralelo ao review. Diff contra a base `23943406`: `scripts/jarvis`, `scripts/jarvis-forge`, README, fragmento, duas specs de mutantes novas, a âncora realinhada em `v049-jarvis-limpa-wt-2.json` e os dois arquivos de teste.

- ci: ebc7d3499fe9fb3a9d06514ebd1c85b655211eb2 verde
O run do `pull_request` do `ebc7d349` concluiu com sucesso; os checks (suíte 1 a 10 de 10, teto de pulados, instalação, e2e, as três specs de mutação) estavam verdes, fora `bateria (espera parecer)`.

## Critério → teste → resultado
Não há `CA-n` (pedido de controle do Forge); a obrigação é a tabela de ataques do C10b (`docs/arquitetura/copia-leve-disco.md`, linhas 285 a 290). O vermelho foi rodado por mim.

| Ataque do C10b | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| URL do origin trocada (`ext::`, `file://`, `core.sshCommand`) | `tests.test_forge_copia_varrer` (C10, lista positiva e BLINDADO); o atalho não lê a URL | URL fora da lista positiva | fora do diff; guarda herdada, sem alteração no `bin/forge-copia` |
| ferramenta que não é a da vigente ou do plugin | `test_a_ferramenta_roda_isolada_mesmo_com_pythonpath`, `test_ferramenta_so_do_plugin_instalado` | `python3 -I`, PYTHONPATH hostil, plugin só o instalado | passou; o vermelho caiu na base |
| sem rede, sem credencial (falha) | `test_enviadas_que_falha_avisa_e_nao_vira_o_rc_da_sessao` (nos dois arquivos), `test_apagar_que_falha_ainda_roda_o_enviadas_e_avisa` | rc do claude preservado, aviso na tela | passou; o vermelho caiu na base |
| `ls-remote` ou `gh` pendurado | `test_enviadas_pendurado_e_cortado_pelo_teto`, `test_o_enviadas_recebe_o_que_sobrou_do_teto`, `test_sem_sobra_do_teto_o_enviadas_nao_roda`, `test_apagar_cortado_pelo_teto_nao_roda_o_enviadas` | teto exato, sobra zero, `timeout 0` | passou; o vermelho caiu na base, salvo o último (guarda negativa, ver nota) |
| vigente antiga sem o modo | `test_vigente_sem_o_modo_roda_so_o_apagar_e_avisa` | vigente sem `"--enviadas"` | passou; o vermelho caiu na base |
| cópia da sessão que está fechando | trava de 60 min da `forge-copia` (`tests.test_forge_copia_varrer`, C10) | cópia recém-usada | fora do diff; guarda herdada |
| `FORGE_LIMPEZA=0` | `test_forge_limpeza_0_desliga...` nos dois arquivos | nenhuma chamada dos dois modos | passou; guarda que já passava na base (ver nota) |

Nota: os testes que passam na base (guardas negativas: o `--enviadas` não roda com teto cortado, `FORGE_LIMPEZA=0` e o `--limpar` só com `--apagar`) só têm sentido contra um código que passe a chamar o modo; quem os prova é a mutação (abaixo), não o vermelho.

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 239434065fc960ac1ddbd49455b6d74037bbe658 --modulos test_jarvis_forge_limpeza,test_jarvis_limpa_wt`, saída 0.

```
vermelho: base=239434065fc9 head=ebc7d3499fe9 módulos=test_jarvis_forge_limpeza,test_jarvis_limpa_wt (restrito por --modulos)
vermelho: [1/2] test_jarvis_forge_limpeza H 10.5 s, B 8.3 s; 21 s no total
vermelho: [2/2] test_jarvis_limpa_wt H 10.9 s, B 7.4 s; 39 s no total
contagem: não prova (passa na base)=21; prova (asserção)=20
```

Os 20 que provam incluem os 8 novos do `jarvis-forge`, os 5 novos do `jarvis` e os testes antigos que agora esperam as duas chamadas; nenhum teste cai no HEAD.

## Mutação
`bin/forge-mutante` das três specs numa rodada: `tests/mutantes/v049-copia-fechar-enviadas.json`, `-2.json` e `v049-jarvis-limpa-wt-2.json` (a âncora realinhada). Saída 0: 12 mutantes das duas specs novas, mais 8 da spec realinhada, todos `morreu`, 0 sobreviventes, 0 sem veredito (as linhas de `scripts/jarvis-forge` 129 a 134 e 144, e de `scripts/jarvis` 131 a 135, 143, 149 a 155, 171 e 180). O job `mutação (specs do diff)` do CI, nas três specs, também ficou verde.

`bin/forge-mutante --cobertura --base 239434065fc9`: toda condição Python mudada está coberta. Restam como "texto sem mutante" só linhas de eco, a declaração `local ... inicio=$SECONDS` e o valor padrão `modo=--enviadas`; o primeiro e o segundo não decidem regra, e o terceiro quebraria os testes de fechar (a chamada do modo deixaria de ocorrer), então não os conto como achado. A spec `v049-jarvis-limpa-wt-2.json` aparece "editada" só pelo realinhamento do `de`, que o autor declarou.

## Janela de carga
`cpu.pressure` não existe neste cgroup; pelo `cpu.stat` (usage, throttled): início `usage_usec 243206797609 / throttled_usec 37987976459`, fim `243374461136 / 37988339251`. A rodada correu com a máquina folgada (load1/nproc 0.00; o `forge-mutante` anotou folga).

## Cenários extras que li no diff
- `|| rc=$?` sem `|| true`: se o `--apagar` falha (rc 1) e o `--enviadas` passa, o rc 1 permanece e vira aviso; se o `--enviadas` falha depois do `--apagar` ok, o aviso sai; 124 em qualquer dos dois corta e avisa; o rc da sessão fica o do claude. Cobertos pelos testes acima.
- `--limpar` à mão segue só com o `--apagar`; vigente sem o modo gera dois avisos (o do modo e o do `varrer` quando também não tem `varrer`), sem efeito.
- Não verificado por mim, e o PR o diz: fechamento real contra o GitHub; os testes usam `forge-copia` e `timeout` falsos, e o `ls-remote` e o `gh` reais estão nos testes do C10.

## Afrouxa regra
O PR traz a marca `afrouxa-regra` (LIMPEZA-AO-FIM-DO-ITEM) e a decisão D3 do dono; o rótulo é do dono, fora do domínio do QA. Não há `skip` nos testes novos.

## Defeito achado (conferido depois do parecer de segurança, que o apontou primeiro)
Sonda minha, a mesma conta de `scripts/jarvis:133` e `scripts/jarvis-forge:132` (a do resto do teto, `teto_limpeza` menos o tempo gasto): a validação de `FORGE_LIMPEZA_TETO` aceita de 1 a 300 com até 3 dígitos e deixa passar zero à esquerda; o bash lê `080` como octal.

```
bash -c 'teto=080; echo $((teto - (SECONDS - 0)))'
bash: line 1: 080: value too great for base (error token is "080")
bash -c 'teto=010; echo $((teto-1))'
7
```

Efeito: com `080` ou `099` o fechar do `jarvis` aborta na conta e a sessão sai 1, não com o código do claude; com `010` o `--enviadas` recebe teto de 8 s em vez de 10. Meu plano não tinha a fronteira "zero à esquerda" no teto, e a bateria do autor também não: nenhum teste novo e nenhum mutante a cobre. Severidade alta (o rc do claude é regra do atalho e o claude reabre depois de fechado). Quem corrige: o autor (forçar base 10 na conta, ou recusar zero à esquerda na validação), com um teste por atalho e um mutante na linha da conta. Na volta rodo `forge-check parecer delta` e retesto só o delta.

Reprovado por um defeito provado; o resto do diff está de acordo (vermelho visto, nenhum mutante sobrevivente, CI do head verde).

## Achados
- A1 (bloqueante) scripts/jarvis:133 · FORGE_LIMPEZA_TETO=080 ou 099 passa a validação e quebra a conta do resto (octal): o fechar aborta e a sessão sai 1, não com o rc do claude; sem teste nem mutante na fronteira (sonda acima)
- A2 (bloqueante) scripts/jarvis-forge:132 · mesma conta: 080 faz o --enviadas e o aviso sumirem em silêncio e 010 vira teto de 8 s; corrigir junto do A1 (base 10 na conta) com teste e mutante nos dois atalhos

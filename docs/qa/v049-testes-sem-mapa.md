---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-mapa
commit: d0b9028266d68c366b5aa4359f5936cccba280e5
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1496, FORGE-TESTES-SEM-MAPA, E1.2240)

- ci: d0b9028266d68c366b5aa4359f5936cccba280e5 verde
Comentário: `gh run list` na branch: CI, Catraca e Obsoletas do `d0b90282` concluídos em success; o descendente `f50b0ab7` (diff só em docs/reviews/ e docs/security/) também, e no `gh pr checks 1496` só falta `bateria`, que espera este parecer. A suíte inteira não foi rerrodada (PARECER-LE-O-CI).

## Revalidação da volta 2 (delta 6d3297c2..d0b90282, E1.2264)

O delta do domínio do QA: a guarda de `planejar` em `bin/forge-testes:422` passa de "é pasta" para "não é arquivo no disco" (achado A3 da segurança: a pasta apagada e a que nunca existiu iam para a lista de sem mapa e davam "nada a rodar" com rc 0), três testes novos e as duas specs de mutantes. Os testes antigos que pediam um nome sem mapa agora criam o arquivo antes (o que não existe vai à completa).

Vermelho antes do verde, rodado por mim (`bin/forge-testes --vermelho 6d3297c2 --modulos test_testes_tocados`, rc=0, 193 s; as cópias reverteram `bin/forge-testes` e o fragmento do changelog):
```
vermelho: base=6d3297c2f056 head=d0b9028266d6 módulos=test_testes_tocados (restrito por --modulos)
tests.test_testes_tocados.Execucao.test_pasta_apagada_ou_inexistente_pedida_segue_na_completa · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.ExecucaoAfetados.test_pasta_apagada_ou_inexistente_pedida_segue_na_completa · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.Mapa.test_com_a_lista_sem_mapa_o_caminho_que_nao_e_arquivo_no_disco_segue_na_completa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=241; prova (asserção)=3; pulado=1
```
Nenhum teste cai no head. Os 3 métodos cobrem os casos por `subTest`: no `Mapa`, `tests/evals`, `pasta-que-nunca-existiu` e `bin/sub-inexistente` (mais o arquivo que existe e segue no aviso); no `Execucao` (herdado por `ExecucaoAfetados`), com `--listar`, `tests/evals`, `tests/evals/`, `pasta-que-nunca-existiu` e o módulo apagado dentro da pasta apagada, e, sem `--listar`, as duas pastas com rc 2 (a completa recusada, nunca rc 0), sem "nada a rodar" e sem criar `.forge`. A contagem do brief (8) é de casos; o veredito do `--vermelho` é por método, e 3 provam. O teste novo do módulo fora do discover (existe no disco, em pasta sem `__init__.py`, segue na completa com a lista de sem mapa) passa na base de propósito: a guarda do módulo de teste já existia e quem a prova é o mutante dela (abaixo), que morre.

Módulo inteiro no head, sem `-I`: `python3 -m unittest tests.test_testes_tocados` → `Ran 245 tests in 96.778s`, `OK (skipped=1)`. Sondas à mão sempre com `--listar`: `pasta-que-nunca-existiu` e `tests/evals` devolvem `suíte completa (<pasta> sem mapa)`.

Mutantes das duas specs, numa chamada só, `bin/forge-mutante tests/mutantes/v049-testes-sem-mapa.json tests/mutantes/v049-testes-sem-mapa-2.json` (a 1.ª tentativa saiu 2 por carga, sem nada executado; repetida quando a máquina teve folga, `load1/nproc 0.00`):
```
forge-mutante: pedido=v049-testes-sem-mapa rev=d0b9028266d6 spec=aefc25840e733d5e8de4dae23ed03ec23e97969edcc59264cc9a3789e2aa1f7d spec=3d52cc8d3062b0200e365f85930c60fc02b1bb2b6a819c979a3a3b361fb69112
morreu · bin/forge-testes:419
morreu · bin/forge-testes:419
morreu · bin/forge-testes:1650
morreu · bin/forge-testes:1657
morreu · bin/forge-testes:1657
morreu · bin/forge-testes:1674
morreu · bin/forge-testes:419
morreu · bin/forge-testes:1657
morreu · bin/forge-testes:422
morreu · bin/forge-testes:422
morreu · bin/forge-testes:422
rc=0
```
Os 11 morreram, nenhum sobrevivente: 8 da primeira spec (um deles agora também derrubado pelo teste do módulo fora do discover) e 3 da segunda. O terceiro da segunda é o novo: volta a condição para "é pasta" e cai nos testes da pasta apagada e inexistente, o que prova que `is_dir` não bastava. A única condição Python mudada no delta (linha 422) tem os três mutantes (desligada, sempre ligada, o sentido antigo); nenhuma linha de guarda mudada ficou sem mutante.

Carga (cgroup sem `cpu.pressure`; `cpu.stat`): `usage_usec` 148828852889 no início do vermelho e 149846498742 ao fim dele; no fim das sondas, `nr_throttled` 208421 e `throttled_usec` 18233711527. A máquina teve folga na rodada dos mutantes (`load1/nproc 0.00`).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pasta apagada ou inexistente pedida segue na completa, nunca "nada a rodar" com rc 0 (A3 da segurança) | `Mapa.test_com_a_lista_sem_mapa_o_caminho_que_nao_e_arquivo_no_disco_segue_na_completa`; `Execucao.test_pasta_apagada_ou_inexistente_pedida_segue_na_completa` | pasta apagada, nunca existida, subpasta inexistente, com e sem barra final, módulo dentro da pasta apagada; com e sem `--listar`; arquivo que existe sem mapa segue no aviso | passou; cai na base |
| Módulo de teste existente que o discover não acha segue na completa | `Mapa.test_com_a_lista_sem_mapa_o_modulo_de_teste_fora_do_discover_segue_na_completa` | pasta sem `__init__.py` | passou; passa na base, a prova é o mutante da guarda do módulo |
| Pedidos antigos de nome sem mapa seguem no aviso | os cinco testes de `Execucao` que ganharam a criação do arquivo | arquivo existe no disco | passou |

## Revalidação da volta 1 (delta 4b12c220..7b498d22, E1.2249)

O delta do domínio do QA é a guarda nova em `bin/forge-testes:419` (a pasta pedida sem regra no mapa segue na suíte completa, achado A1 da segurança), o teste de `Mapa`, o de `Execucao` (herdado por `ExecucaoAfetados`) e a segunda spec de mutantes. O CI do `7b498d22` está todo verde (`gh run list` na branch: CI, Catraca e Obsoletas com sucesso); o CI do descendente `127f13bb` (diff só em `docs/reviews/` e `docs/security/`) também, fora `bateria` e `bateria (pareceres)`, que esperam este parecer. A suíte inteira não foi rerrodada (PARECER-LE-O-CI).

Vermelho antes do verde, rodado por mim contra a base do delta (`bin/forge-testes --vermelho 4b12c220 --modulos test_testes_tocados`, rc=0, 175 s; o `revertidos à base` inclui o que veio da develop no merge, e entre eles `bin/forge-testes`, a guarda):
```
vermelho: base=4b12c2200bb1 head=127f13bb0502 módulos=test_testes_tocados (restrito por --modulos)
tests.test_testes_tocados.Execucao.test_diretorio_pedido_segue_na_completa · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.ExecucaoAfetados.test_diretorio_pedido_segue_na_completa · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.Mapa.test_com_a_lista_sem_mapa_o_diretorio_pedido_segue_na_completa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=237; prova (asserção)=3; pulado=1
```
Nenhum teste cai no head. Carga da rodada: cgroup sem `cpu.pressure`; `cpu.stat` com usage 136073233119 us e throttled 17400116498 us no início de uma rodada, e 137274195606 e 17401101080 no fim da outra (throttled quase parado: a máquina teve folga).

Os subtestes do diretório pedido ficam vermelhos antes, cada um por si (`subTest`): `bin`, `.` e `tests` no `Mapa`; `bin`, `bin/` e `.` no `Execucao` (com `--listar`, a saída `suíte completa (<pasta> sem mapa)` e nenhum aviso de "sem teste no mapa"). Na base do delta, a pasta ia para a lista de sem mapa (diff de `planejar`), e os três testes caem lá, como o vermelho acima mostra. O `Execucao` confere ainda que `bin/forge-testes bin` (sem `--listar`) sai com rc 2 (a completa recusada, nunca rc 0 sem teste), sem a mensagem "nada a rodar" e sem criar `.forge` na pasta do teste. A pasta que casa com o mapa (`skills/qa-testing`) segue o plano dirigido, sem cair na completa, e confirmei à mão: `--listar skills/qa-testing` devolve `dirigido (...)`; `--listar bin`, `bin/`, `.` e `tests` devolvem `suíte completa (<pasta> sem mapa)`, rc=0.

Mutantes do delta, `bin/forge-mutante tests/mutantes/v049-testes-sem-mapa-2.json --base 4b12c220` (rc=0; o semáforo da máquina saiu 3 e a rodada seguiu pela folga que o próprio forge-mutante mediu):
```
base=4b12c2200bb1075d6da369baa36f3da6ede54873 mb=4b12c2200bb1075d6da369baa36f3da6ede54873 rev=127f13bb05020a7988d8c3e04f24be592ac3912d
forge-mutante: pedido=v049-testes-sem-mapa rev=127f13bb0502 spec=fd6c6992bd6fefd8d94a3c185bb66735aa008ba06793c845411e6dd3ea7267ba
morreu · bin/forge-testes:419   (a guarda da pasta pedida desligada: a pasta cai na lista de sem mapa)
morreu · bin/forge-testes:419   (a guarda sempre ligada: a pasta que casa com o mapa cai na completa)
```
Os dois morreram, nenhum sobrevivente. A única condição Python nova do delta (linha 419) tem os dois mutantes, um para cada sentido; nenhuma linha de guarda mudada ficou sem mutante.

Observação de processo: ao sondar à mão `bin/forge-testes bin` na minha cópia, a suíte completa começou a rodar localmente (o plano completo não recusou na hora, fora do sandbox de teste) e não consegui encerrá-la; ela só escreve em `.forge/` da minha cópia descartável e não entra na prova. O rc 2 da execução com `bin` está provado pelo teste de `Execucao`, no ambiente isolado dele.

## Rodada anterior (head 4b12c220)

O código testado é o de `4b12c220`; os dois commits seguintes (`426cfb54` e `00a9e98d`) só trazem `docs/reviews/` e `docs/security/`. No `4b12c220` os checks de suíte (10 partes), mutação (lista e specs do diff), instalação, verificações longas, passos, teto de pulados e a bateria de pareceres estão verdes; `catraca` e `catraca (conferência)` têm uma execução vermelha e uma verde no mesmo sha, e ficam fora da conta pelo brief (esperam o parecer). A suíte inteira não foi rerrodada aqui (PARECER-LE-O-CI).

Obrigação: não há `CA-n` numerado; a obrigação é o cartão FORGE-TESTES-SEM-MAPA (decisão do dono de 10/12 18:45): caminho pedido sem regra no mapa nem teste pela convenção avisa em stderr com o nome do arquivo e roda só o que os outros caminhos acham; com zero teste, rc 0; o plano do diff, o teste apagado e o que altera o mapa seguem na suíte completa.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caminho sem mapa avisa e roda só o que os outros acham | `Execucao.test_caminho_sem_mapa_avisa_e_roda_so_o_que_os_outros_acham`; `Mapa.test_com_a_lista_sem_mapa_o_caminho_vai_para_ela_e_nao_para_a_completa` | mistura sem mapa + com mapa; sem a lista o plano completo é o de antes | passou; cai na base |
| Só caminho sem mapa: aviso, "nada a rodar", rc 0, sem pasta `.forge` | `Execucao.test_so_caminho_sem_mapa_pedido_avisa_e_sai_com_zero_sem_rodar` | zero teste; mensagem distinta de "nada alterado" | passou; cai na base |
| Nomes mantidos (`test_caminho_sem_mapa_cai_na_completa_e_o_alterado_no_git_nao_conta`, `test_caminho_comecado_por_hifen_so_depois_de_dois_hifens`) com valor esperado trocado | os próprios; conferidos no diff e no vermelho | alterado no git e não citado não conta; caminho começado por hífen | passou; caem na base (o valor novo é o do cartão) |
| ALTERA_O_MAPA e o próprio script seguem na completa, em qualquer ordem dos argumentos | `Execucao.test_altera_o_mapa_segue_na_completa_junto_de_caminho_sem_mapa` (2 protegidos x 2 ordens) | ordem dos caminhos; sem aviso no plano completo | passou |
| Plano do diff (sem caminho pedido) segue na completa | `Execucao.test_diff_sem_caminho_pedido_segue_na_completa`; `Mapa.test_caminho_sem_mapa_cai_na_completa` (herdado, sem mudança) | `planejar` sem a lista devolve o mesmo que antes | passou; também passa na base (controle) |
| Teste apagado segue na completa mesmo com a lista | `Mapa.test_com_a_lista_sem_mapa_o_caminho_vai_para_ela_e_nao_para_a_completa` (última asserção) | módulo de teste inexistente + arquivo sem mapa | passou |
| Caminho com mapa não avisa | `Execucao.test_caminho_com_mapa_nao_avisa` | falso positivo do aviso | passou |
| Pasta pedida sem regra no mapa segue na completa (volta 1, achado A1 da segurança) | `Mapa.test_com_a_lista_sem_mapa_o_diretorio_pedido_segue_na_completa`; `Execucao.test_diretorio_pedido_segue_na_completa` | pasta `bin`, `bin/`, `.`, `tests`; pasta que casa com o mapa segue dirigida; rc 2 sem `--listar` | passou; caem na base do delta |

## Cenários e resultado real

Vermelho antes do verde, rodado por mim (saída 0; carga: cgroup sem `cpu.pressure`, `cpu.stat` com usage 123701020467 us no início e throttled 15827181703 us; a rodada levou 194 s):
```
vermelho: base=614739fadadf head=4b12c2200bb1 módulos=test_testes_tocados (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-testes-sem-mapa.md
contagem: não prova (passa na base)=226; prova (asserção)=10; prova (exceção)=1; pulado=1
rc=0
```
Os 11 que provam são os cinco testes novos ou alterados de `Execucao`, os mesmos cinco repetidos em `ExecucaoAfetados` (a classe herda) e o de `Mapa` (erro de chamada com 3 argumentos na base). Nenhum cai no HEAD. O pulado é herdado.

Módulo inteiro no head, sem `-I`: `python3 -m unittest tests.test_testes_tocados` → `Ran 238 tests in 90.885s`, `OK (skipped=1)`, rc=0.

Sondas à mão na cópia (comandos reais, não os testes):
- `bin/forge-testes LICENSE` → stderr `forge-testes: sem teste no mapa: LICENSE; roda só o que os outros caminhos pedidos acham. O CI do PR roda a suíte inteira.` e `nada a rodar (nenhum teste para os caminhos pedidos).`, rc=0 (zero teste, rc 0).
- `bin/forge-testes --listar LICENSE bin/forge-sugerir` → aviso nomeando LICENSE e plano `dirigido (...)` só do que o outro caminho acha, sem suíte completa; rc=0.
- `bin/forge-testes --listar LICENSE tests/config.json` → `suíte completa (tests/config.json altera o mapa ou a configuração)`, sem aviso de sem mapa; rc=0 (ALTERA_O_MAPA continua na completa).
- `--completa` com caminho segue recusado (uso inválido); `--afetados LICENSE` mantém o plano de antes, sem o aviso novo.

Plano do diff: o ramo sem caminho pedido chama `planejar(caminhos)` sem a lista (`bin/forge-testes`, bloco do `else` perto da linha 1649), então o valor padrão `None` preserva a suíte completa; o teste `test_diff_sem_caminho_pedido_segue_na_completa` prova com um arquivo novo sem mapa no diff.

Mutantes, `bin/forge-mutante tests/mutantes/v049-testes-sem-mapa.json` (a 1.ª tentativa saiu 2 por carga, sem nada executado; repetida com `--processos 2` quando a máquina teve folga, `load1/nproc 0.00`):
```
forge-mutante: pedido=v049-testes-sem-mapa rev=4b12c2200bb1 spec=65e656ee4d7f14c40fb2ee1bf70ba3235519e2a044393fc7dda2530c9f3703df
morreu · bin/forge-testes:417
morreu · bin/forge-testes:417
morreu · bin/forge-testes:1645
morreu · bin/forge-testes:1652
morreu · bin/forge-testes:1652
morreu · bin/forge-testes:1669
morreu · bin/forge-testes:417
morreu · bin/forge-testes:1652
rc=0
```
Os 8 morreram, nenhum sobrevivente. Cobertura contra o diff (`bin/forge-mutante --cobertura --base 614739fadadf76fc2169927673932cd9be223e16`): as três condições novas (linhas 417, 1652 e 1669) têm mutante declarado; o ramo da linha 1645 (a passagem da lista ao plano) também tem o seu. Nenhuma linha de guarda mudada ficou sem mutante.

Limite conhecido, dentro do pedido: um caminho de hook ou de pipeline sem teste (por exemplo `.githooks/pre-push`) pedido sozinho agora sai com rc 0 e aviso, sem rodar nada local; é a decisão do dono, e o CI do PR roda a suíte inteira (o aviso diz isso).

---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-mapa
commit: 4b12c2200bb1075d6da369baa36f3da6ede54873
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1496, FORGE-TESTES-SEM-MAPA, E1.2240)

- ci: 4b12c2200bb1075d6da369baa36f3da6ede54873 verde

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

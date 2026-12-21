---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-retomada
commit: d0b67f3668cebb213474f014e7005eedf0cd1208
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 o hook agentes recusa disparo e retomada quando a cópia do agente sumiu (PR 1647, P5b do COPIA-APAGA-AO-ENVIAR)

- ci: d0b67f3668cebb213474f014e7005eedf0cd1208 verde
`gh pr checks 1647` no head d0b67f36 (run 50908989517, mesmo sha do `gh pr view`): suíte 3.12 partes 1 a 10, instalação, teto de pulados, catraca (conferência), mutação das três specs do diff, mutação (lista das specs) e verificações longas: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

O parecer anterior (head c7fe2348, aprovado) segue abaixo; a seção final revalida o delta c7fe2348..d0b67f36.

Sem especificação de UX (controle de hook). Obrigações: o cartão COPIA-APAGA-AO-ENVIAR, corte P5b (M10 no disparo e M14 na retomada), lidas do texto do pedido e da changelog, sem ler o código do autor para montar a lista.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Disparo com a cópia "já criada" apagada é recusado (R-BRIEF), citando a cópia | `Disparo.test_copia_apagada_recusa_citando_a_copia`; fixture `copia-some-disparo-recusa` | pasta inexistente | passou; vermelho na base (asserção) |
| Pasta recriada fora de cópia do repositório (cai no git do quadro) recusa | `Disparo.test_pasta_recriada_fora_de_copia_recusa` | pasta vazia recriada | passou; vermelho na base |
| Atalho (link) para a cópia recusa | `Disparo.test_link_para_a_copia_recusa` | link | passou; vermelho na base |
| Cópia em outra branch recusa | `Disparo.test_copia_em_outra_branch_recusa` | branch diferente do brief | passou; vermelho na base |
| Cópia presente e na branch libera (também suja) | `Disparo.test_copia_presente_e_na_branch_libera`, `test_copia_suja_na_branch_libera`; fixture `copia-some-presente-libera` | caminho feliz, árvore suja | passou; guarda de falso positivo |
| Brief de parecer, sem a frase da cópia ou sem `Branch:` não recusa | `Disparo.test_brief_de_parecer_com_a_copia_apagada_libera`, `test_brief_sem_a_frase_da_copia_libera`, `test_brief_sem_branch_libera` | etapa de parecer, campo ausente | passou |
| Sem selo, segue a recusa do selo (a nova não a mascara) | `Disparo.test_sem_selo_segue_a_recusa_do_selo` | ordem das recusas | passou |
| Retomada por `SendMessage` com a cópia apagada ou em outra branch recusa e não reserva | `Retomada.test_copia_apagada_recusa_e_nao_reserva`, `test_copia_em_outra_branch_recusa`; fixture `copia-some-retomada-recusa` | recusa antes da reserva | passou; vermelho na base (asserção) |
| Retomada com a cópia presente libera e reserva | `Retomada.test_copia_presente_e_na_branch_libera_e_reserva` | feliz | passou |
| Só o brief do autor retomado conta; brief trocado depois do autor não conta (hash) | `Retomada.test_so_o_brief_do_autor_retomado_conta`, `test_brief_trocado_depois_do_autor_nao_conta` | outro autor, sha256 diferente | passou |
| Erro de leitura libera e registra (autores ilegível, brief do autor ilegível, entrada fora do objeto, erro na conferência) | `Retomada.test_autores_ilegivel_libera`, `ErroLibera.*` (3 testes) | falha segura que não trava o fluxo | passou; 3 vermelhos por API ausente |
| O autor guarda os briefs dele e a retomada herda só os do mesmo id | `AutorGuardaOBrief.*` (4 testes); `Encerra` (módulo existente, esperado atualizado) | com e sem brief; id alheio | passou; 2 vermelhos na base, os outros guardam fronteira |

## Cenários e resultado real
- Afetados no PC: `python3 -m unittest tests.test_agentes_copia_some tests.test_agente_encerra`: 51 testes, OK. `tests.test_hooks -k copia`: 11 testes, OK (as 3 fixtures novas). O módulo `tests.test_hooks` inteiro estourou o prazo local (carga da máquina); vale o CI (suíte 3.12 verde nas 10 partes).
- Vermelho antes do verde (`bin/forge-testes --vermelho 477548e93f4a9d0f53cf3dabe0601f1dac579726 --modulos test_agentes_copia_some`): nenhum teste cai no HEAD (todos `H=ok`); `contagem: não prova (passa na base)=12; prova (API ausente)=3; prova (asserção)=7; prova (exceção)=1`. Os 12 que passam na base são os de falso positivo ou de fronteira (libera), que existem para o mutante que afrouxa a recusa no sentido contrário.
- Cobertura de mutantes (`bin/forge-mutante --cobertura --base 477548e9`, `rev=c7fe2348`): toda condição Python mudada tem mutante declarado (linhas de `hooks/agentes.py` 902, 1018, 1021, 1034, 1043, 1047, 1055, 1062 e as de conferir_brief e da herança de briefs); nenhuma sai "sem mutante".
- Mutação: a carga da máquina estava acima do teto (loadavg 4 a 6 em 4 CPUs), então não rodei os mutantes à mão; valem as specs do mesmo head no CI: `mutação (specs do diff)` das três specs (`v049-copia-apaga-retomada.json`, `-2.json`, `-3.json`) e `mutação (lista das specs)`, todas pass, o que quer dizer saída 0 (nenhum sobrevivente).
- Janela de carga: `/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); `cpu.stat` no início `usage_usec 25921764250`; loadavg do nó (só como contexto, não vale como medida) 4,3 no início e 6,2 no fim. Só testes afetados rodaram; sem rodada longa.
- Acessibilidade e E2E de navegador: não se aplicam (sem tela).
- Afrouxamento: não. O diff só acrescenta recusas (R-BRIEF); o erro de leitura libera, como o cartão pede, e fica registrado em `erros.log`.

## Revalidação do delta (c7fe2348..d0b67f36; `forge-check parecer delta`: revalida sim)
- Diff no domínio: `hooks/agentes.py` (a retomada confere também a cópia do brief "(novo)", por um parâmetro de forma; o disparo segue só com a "já criada"; o brief que o leitor recusa, como o de mais de 256 KiB, fica de fora sem soltar a conferência dos demais), `tests/test_agentes_copia_some.py` e a spec de mutantes `-3`. Só acrescenta recusa (R-BRIEF); nenhum afrouxamento.
- Testes novos: retomada "(novo)" sem cópia recusa (rc=2); com cópia libera; disparo "(novo)" sem cópia libera; brief acima de 256 KiB não solta o outro brief. `python3 -m unittest tests.test_agentes_copia_some`: 27 testes, OK.
- Vermelho (`bin/forge-testes --vermelho c7fe234870f5487d5ebce97636445db15ee22584 --modulos test_agentes_copia_some`): nenhum cai no HEAD; `prova (asserção)=2` (retomada "(novo)" com cópia apagada; brief recusado pelo leitor) e `não prova (passa na base)=25` (fronteiras de "libera" e herdadas).
- Mutação: os mutantes novos do delta estão na spec `-3` (forma da retomada; brief recusado). A máquina ficou acima do teto (o semáforo saiu 3 e `forge-mutante --base c7fe2348` não executou nada), então não rodei à mão; vale o job do CI no mesmo sha d0b67f36: `mutação (specs do diff)` das specs `-3`, `-2` e da base, e `mutação (lista das specs)`, todos pass (saída 0, sem sobrevivente).
- Janela de carga: sem `cpu.pressure`; `cpu.stat` usage_usec 33286337841 no início e 33305410284 no fim (rodada curta, só afetados).

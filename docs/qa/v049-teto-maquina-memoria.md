---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teto-maquina-memoria
commit: 769a2cb9c6a4db70304d1055c46842c8fbb50a74
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049, PR 1363, total da máquina pela soma do teto_agentes (E1.1186)

Classe C, controle (`hooks/agentes.py`, `bin/forge-testes`). Escopo completo no head 769a2cb9 (diff `572c8ee3..769a2cb9`). O QA do head b86f2b33 ficou sem veredito; este o substitui.

- ci: 769a2cb9c6a4db70304d1055c46842c8fbb50a74 verde
  - `gh pr checks 1363` (headRefOid 769a2cb9): suíte 1/10 a 10/10, instalação, verificações longas, passos, pareceres, teto de pulados, `catraca`, `catraca (conferência)` e `árvore já provada na develop` em `pass`. Pendente só `bateria (espera parecer)`, que espera os pareceres.

## Critério → teste → resultado
Sem especificação UX; os critérios vêm da decisão do dono de 09/12 08:08 (1a) e do corpo do PR (ataques 1 a 5, segurança A1 e A2).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Dois ativos com teto 6, memória folgada: 6 para cada, 12 na máquina | `Ataques.test_1_*` (2 testes) | máximo (sexta e sétima vagas) | passou |
| Trava de memória no piso recusa como antes | `Ataques.test_2_*` | piso exato (2,0 e 1,5 GB) e logo acima (2,1) | passou (igual à base) |
| Carga alta não muda a recusa | `Ataques.test_3_*` | load 99 com memória abaixo e acima do piso | passou (igual à base) |
| Um projeto só: teto de sempre | `Ataques.test_4_*` | com e sem `teto_agentes` | passou (igual à base) |
| Sem medida de memória: total de antes | `Ataques.test_5_*` | memória None | passou (igual à base) |
| Teto por projeto como o hook dele calcula; fora da forma dá None | `TetoConfigurado` (3 testes) | sem teto_agentes, zero, negativo, config não objeto, ativo sem teto | passou |
| A1: atalho simbólico, FIFO, arquivo grande e JSON fundo dão None | `LeituraDoOutroProjeto` (4 testes) | FIFO sem esperar, acima de TETO_DE_BYTES, RecursionError | passou |
| A2: uma abertura só (ritmo do dict lido) | `UmaAberturaSo` (2 testes) | troca do arquivo depois da leitura | passou |

## Provas
- Testes afetados no head: `python3 -m unittest test_teto_maquina_memoria` (em `tests/`): `Ran 15 tests`, `OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 572c8ee3e4cdc8f1389ecf22627b4b40bfae01a6 --modulos test_teto_maquina_memoria`, rc=0:
  `vermelho: base=572c8ee3e4cd head=769a2cb9c6a4 módulos=test_teto_maquina_memoria (restrito por --modulos)`; revertidos à base: bin/forge-testes, changelog.d/v049-teto-maquina-memoria.md, hooks/agentes.py (e os dois pareceres); contagem: `não prova (passa na base)=4; prova (API ausente)=10; prova (asserção)=1`. Os 4 que passam na base são os ataques 2 a 5, de propósito: guardam que a trava de memória, a carga alta, o projeto único e a falta de medida seguem iguais.
- Sensível da catraca: trava de memória e carga alta seguem recusando igual. Os ataques 2 e 3 passam na base e no head, e a recusa por memória baixa vem antes da máquina no `lancar`; sem a medida de memória `teto_de` é None (ataque 5, M4 e M6 o guardam).
- Mutação: o `bin/forge-mutante` recusou pela carga neste ambiente; pela decisão do time (11:11) não rodei à mão e apoio o veredito no log do autor `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-teto-maquina-memoria-tech-lead.log`, cujo `head=769a2cb9c6a4db70304d1055c46842c8fbb50a74` bate com o `commit:` (specs v049-teto-maquina-memoria.json e -2.json): M1 a M10 `morreu`, `rc=0`; M2, M5 e M8 morrem por erro do teste declarado, que passa sem o mutante.
  Conferência de cada mutante contra o teste que o mata (lido, sem rodar):
  - M1 (`if True`) e M3 (`> -3`): `test_sem_teto_agentes_ou_fora_da_forma_...` cobre config sem teto e teto zero ou negativo.
  - M2 (except sem TypeError e AttributeError): o mesmo teste traz config que não é objeto e `teto_maximo` fora da forma.
  - M4 (`if True`) e M6 (`if False`): `test_5_sem_medida_...` exige o total de antes sem memória.
  - M5 (`if tetos`): `test_um_ativo_sem_teto_agentes_...` exige o total de antes com um ativo sem teto.
  - M7 (sem o próprio projeto): `test_1_a_parte_de_cada_um_e_6_de_12`.
  - M8 (sem RecursionError): `test_json_fundo_demais_da_none`; M9 (`read_text`): FIFO, atalho simbólico e acima do teto de bytes; M10 (reabrir o ritmo): `UmaAberturaSo`, os dois testes.
  Lista contra o diff: as guardas de condição do diff (`config.get("teto_agentes")`, o except, `type(teto) is int and teto > 0`, `if teto_de else`, `if None not in tetos`, `None if memoria is None`, `ritmo_valido(...) or`) têm mutante, mais a leitura regular e o `self.pasta` na soma. Nenhum sobrevivente; linha de guarda sem mutante: nenhuma.
- Janela de carga (cgroup sem `cpu.pressure` neste kernel; `cpu.stat`): início 12:34:51 `usage_usec 38437345072 nr_throttled 65193 throttled_usec 12300824337`; fim 12:35:06 `usage_usec 38459860107 nr_throttled 65196 throttled_usec 12300978123` (3 períodos limitados, 0,15 s). Vale para o vermelho e os testes afetados; a mutação vale pelo log do autor.

## Cenários e resultado real
Nenhum bug. Teste novo vermelho na base e verde no head; CI do head verde fora a bateria que espera pareceres. Médios e baixos: nenhum.

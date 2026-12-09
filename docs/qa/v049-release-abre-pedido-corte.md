---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido-corte
commit: d56552fbb000b8a587d23458f07a7891b743de89
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (E1.1163, PR 1360, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 2)

Primeira rodada, escopo completo, sobre o diff 572c8ee3..d56552fb (bin/forge-fechar, tests/test_fechar_corte_pedido.py, tests/mutantes/v049-release-abre-pedido-corte.json, changelog.d). Classe C (sensível da catraca). Cópia própria por `forge-copia clone`; plano nascido do objetivo e dos "Ataques antes do código" do PR, sem critérios `CA-n` de UX (a demanda é uma ferramenta, sem tela: acessibilidade e E2E de navegador n/a).

- ci: d56552fbb000b8a587d23458f07a7891b743de89 verde

Leitura do CI (`gh pr checks 1360`): as 10 partes da suíte, instalação, teto de pulados, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde falta parecer), catraca e conferência, árvore já provada: todos pass; só `bateria (espera parecer)` pendente, que espera os pareceres)

## Critério → teste → resultado
Obrigações nomeadas: o objetivo do PR (cinco ataques) e a regra RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA; sem `CA-n`.
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1 corte no teto abre `release-V` e diz `aberto` | test_no_teto_abre_o_pedido_da_versao | pedido novo com `Depende de:` herdado | passou |
| O2 `--dry-run` só diz `rodaria`, nada gravado, marca não sobe | test_dry_run_so_diz_que_rodaria | nada escrito em `docs/pedidos` nem no origin | passou |
| O3 pedido já existente fica igual, diz `já existia`, sem aviso | test_pedido_ja_existente_fica_igual | arquivo do dono intacto (rc 1 do script) | passou |
| O4a script sai 2 (pasta inexistente): só aviso, marca fica | test_script_que_falha_so_avisa | rc 0, PR e ramo no origin | passou |
| O4b script ausente (sem `scripts/` ao lado): só aviso | test_script_ausente_so_avisa | rc 0, pedido não criado | passou |
| O5 ramo da marca já no origin: abre o pedido que falta, sem `gh pr create` | test_marca_ja_no_origin_abre_o_pedido_que_falta | ramo existente | passou |

## Execução (head d56552fb; árvore do parecer 61038116, que só soma pareceres)
- `python3 -m unittest tests.test_fechar_corte_pedido tests.test_abrir_pedido_release`: 18 testes, OK, 8,0 s.
- Vermelho antes do verde (`bin/forge-testes --vermelho 572c8ee3 --modulos test_fechar_corte_pedido`), saída:
```
vermelho: base=572c8ee3e4cd head=610381164e30 módulos=test_fechar_corte_pedido (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-release-abre-pedido-corte.md, docs/reviews/v049-release-abre-pedido-corte.md, docs/security/v049-release-abre-pedido-corte.md
mantidos no HEAD: tests/mutantes/v049-release-abre-pedido-corte.json, tests/test_fechar_corte_pedido.py
... test_dry_run_so_diz_que_rodaria · H=ok · B=falha · prova (asserção)
... test_marca_ja_no_origin_abre_o_pedido_que_falta · H=ok · B=falha · prova (asserção)
... test_no_teto_abre_o_pedido_da_versao · H=ok · B=falha · prova (asserção)
... test_pedido_ja_existente_fica_igual · H=ok · B=falha · prova (asserção)
... test_script_ausente_so_avisa · H=ok · B=falha · prova (asserção)
... test_script_que_falha_so_avisa · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=6
```
Os 6 testes novos provam, nenhum cai no HEAD.

## Mutação
Lista conferida contra o diff: as guardas mudadas são (a) `seco = 1` dentro da função, (b) `|| rc=$?` sem die, (c) o `case` (1 e *), (d) `r != erro` no ramo já no origin, (e) `seco = 1` antes do `rodaria` do dry-run; M1 a M6 cobrem uma a uma. A chamada incondicional depois do `PR da marca em rascunho` não é guarda; sua remoção cai em test_no_teto_abre_o_pedido_da_versao (assevera `aberto`). Sem linha de guarda sem mutante.

Rodada do QA: `bin/forge-mutante tests/mutantes/v049-release-abre-pedido-corte.json` recusou pela carga (rc=2): `pesado: semáforo indisponível no sandbox ... forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Janela de carga (cgroup, sem `cpu.pressure`; `cpu.stat`): `nr_throttled` 57117 de 106156 períodos, `throttled_usec` 11817732585, estável entre o início e o fim da rodada. Pela decisão do time (histórico do pedido, 11:11) o veredito se apoia no log do autor, sem mutante à mão: `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-release-abre-pedido-corte-tech-lead.log` (`head=d56552fbb000...`, `rev=d56552fbb000`, rc=0):
```
M1 · morreu · bin/forge-fechar:2039
M2 · morreu · bin/forge-fechar:2040
M3 · morreu · bin/forge-fechar:2043
M4 · morreu · bin/forge-fechar:2044 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M5 · morreu · bin/forge-fechar:2096
M6 · morreu · bin/forge-fechar:2099
```
Cada mutante lido contra o teste que o mata:
- M1 (`seco = 9` na função): o script rodaria de verdade no dry-run e criaria `release-0.9.1.md`; test_dry_run assevera `rodaria` e `assertFalse(novo.exists())`.
- M2 (`die` no lugar de `rc=$?`): o corte sairia com rc diferente de 0 no script que falha; test_script_que_falha_so_avisa assevera rc 0, PR e ramo no origin.
- M3 (`1)` vira `7)`): rc 1 cairia no `*)` e viraria aviso; test_pedido_ja_existente assevera `já existia` e ausência de `aviso: pedido`.
- M4 (`die` no aviso): rc diferente de 0 (`(erro)`, legítimo: o controle passa sem o mutante); mesmo teste do M2.
- M5 (`!=` vira `=`): no ramo já no origin o pedido não abre; test_marca_ja_no_origin assevera `aberto`.
- M6 (`seco = 9` antes do `rodaria`): o dry-run não imprime o `rodaria`; test_dry_run assevera o regex.
O log é do mesmo head e da mesma spec (hash `313ba744...`); não o rodei de novo, por isso a mutação vale como evidência do autor conferida por leitura, não como rodada do QA.

## Bordas e achados recorrentes (PA-7)
- AR-1 lista de mutantes completa (ver acima). AR-2 ramos de falha com teste de comportamento: rc 2 e script ausente, ambos testados. AR-12 spec ancorada em trecho mudado: o PR declara os trechos das specs `v0481-corte-completo` e `v0480-d4-corte-contador-3` intactos e a suíte do CI (10 partes) está verde no head. AR-5: `python3 -I` na chamada (bin/forge-fechar:2040).
- Não coberto por teste, risco conhecido do PR e aceito: `--laco` chama o `--corte` sem repassar `--quadro` (usa o padrão `~/.forge-contrib`); `release-V.md` existente sem `Depende de:` sai 2 (aviso) em vez de 1. Ambos são cartão do autor, não defeito desta fatia (a marca nunca é desfeita).

Nenhum bug aberto; nenhum arquivo em `docs/qa/bugs/`. Sem achados.

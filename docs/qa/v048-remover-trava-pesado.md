---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-remover-trava-pesado
commit: 0e8bf0b4f99b421cb1aef48968f6e75ac30363a5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: REMOVER-TRAVA-PESADO opção 1b (v048 E14.654, PR 1040)

- ci: 0e8bf0b4f99b421cb1aef48968f6e75ac30363a5 verde

## Achados
- A1 (recomendado) tests/test_pesado_v046.py:208 · o `--vermelho` sai 2 (sem veredito) em 3 testes do módulo: na base a assinatura de `esperar_a_vez` é outra (erro de chamada). A prova de vermelho do órfão vem do mutante M1; vale registrar, não devolve.

## Critério → teste → resultado
| Critério (decisão do dono 29/11, opção 1b) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teto vencido não recusa: segue com aviso (motivo e posição na fila) | `tests.test_hooks.PesadoEsperaESegue.test_espera_o_teto_e_segue_sem_a_vez`; mutante M2 (`sys.exit(2)`) morreu | teto de espera esgotado | passou |
| Sem vigia de prazo que recuse (espera longa não vira recusa) | `test_espera_alem_do_prazo_comum_sem_vigia_que_recuse`; mutante M3 morreu | prazo comum do hook | passou |
| Sessão que acabou só sai da fila, sem recusa, sem aviso, sem pegar a vez | `test_pesado_v046.ProcessoOrfao.test_sessao_que_acabou_sai_da_fila_sem_pegar_a_vez`; M1 morreu | pid da sessão mudou | passou |
| Cartão em "Aguardando o dono" não recusa mais | `aguardando_o_dono` removida; grep em hooks/ sem uso (o `meta.py` é outro hook); fixture de recusa apagada | n/a | passou |
| A espera por carga e memória segue e a fila anda por versão e chegada | `test_pesado_fila` (7 testes), fixtures `*-espera-e-segue`, `*-segue-sem-a-vez`, `teto-diz-a-posicao` | fila ocupada, trava de 10/20 min | passou |
| R-TETO ajustado no texto único ("em fila") | diff de `docs/regras/R-TETO.md` e `docs/hooks.md` | n/a | passou |

## Cenários e resultado real
- Mutantes (`bin/forge-mutante tests/mutantes/v048-remover-trava-pesado.json`, rev 0e8bf0b4f99b): M1 morreu (pesado.py:458), M2 morreu (:470), M3 morreu (:478). `--cobertura --base 89c8f592`: só `isenta` (2, com motivo: função apagada) e `apagada`; nenhuma condição mudada sem mutante.
- Testes do arquivo mudado, local: `python3 -m unittest tests.test_pesado_v046 tests.test_pesado_fila tests.test_hooks.PesadoEsperaESegue`: 25 testes, OK (1 pulado, o zumbi de verdade, que já pulava na base).
- Vermelho: `bin/forge-testes --vermelho 89c8f592104c5bec01390307e2f13b941bee862f --modulos test_pesado_v046,test_pesado_fila`: `vermelho: base=89c8f592104c head=0e8bf0b4f99b`; 2 provam (asserção, em `test_pesado_fila`), 3 sem veredito (erro de assinatura na base, A1), 16 não provam (já passavam), 1 pulado; rc=2. Os testes de `test_hooks` caem nos mutantes M2 e M3.
- Suíte inteira: não rodada aqui (ordem do dono 29/11 20:51); vale o CI do head, todo verde: suíte das 5 partes, teto de pulados, instalação e catraca (conferência).
- Acessibilidade e permissões: n/a (hook de linha de comando).

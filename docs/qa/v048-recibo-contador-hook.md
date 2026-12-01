---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: 01d4ac16452269134b8af312a8882e7595a9e5bd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 recibo-contador-hook (PR 1082, E14.892)

- ci: 01d4ac16452269134b8af312a8882e7595a9e5bd verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RECIBO-CONTADOR-PELO-HOOK: linha do contador igual à da ferramenta | `test_hook_recibo` (linha certa cala; número errado e linha fora do começo voltam; sem contador volta) | rodada anterior à fala do dono não vale; quadro sem "Pronto para fazer" conta zero | passou |
| Recibo antes de acionar agente | `test_agente_*`, `test_recibo_*`, `test_dois_agentes_*` | recibo antigo, texto sem a linha, dois agentes = um motivo | passou |
| Idioma do dono | `test_fala_em_ingles_*`, `test_nota_em_ingles_*`, `test_dono_em_ingles_*`, `test_idioma_do_dono_fora_da_lista_*` | idioma fora da lista não mede | passou |
| Volta uma vez só e silêncio nas demais condições (R-CONFORMIDADE, ADR 0003 item 1) | `test_segunda_parada_*`, `test_fora_da_sessao_*`, `test_sem_mensagem_final_*`, `test_outro_evento_*`, `test_fora_de_projeto_*`, `test_registro_torto_*`; fixtures de `tests/hooks/recibo/` | transcrito torto não derruba; erro interno sai 0 com erros.log | passou |
| Ordens sem corte calado (ordens.py) | `OrdensEmVigor.test_acima_do_teto_*`, fixtures `teto-*-avisa-sem-cortar` | 16 linhas, 2001 caracteres, soma das linhas | passou |

## Evidência
- Vermelho: `bin/forge-testes --vermelho 7cc653a3b1b7 --modulos test_hook_recibo` deu `vermelho: base=7cc653a3b1b7 head=01d4ac164522 módulos=test_hook_recibo` e `contagem: prova (asserção)=27`, saída 0.
- Local: `test_hook_recibo` com 27 testes OK.
- Mutantes (3 specs, 24 mutantes, `--processos 4`): M1 a M24 todos `morreu`, nenhum sobrevivente, nenhum sem veredito. `--cobertura --base 7cc653a3b1b7`: toda condição mudada tem mutante declarado.
- Ponto levantado pelo autor (silêncio provado pelo erros.log fica frouxo sob mutação): não se confirma. `assertCala` exige saída 0, stdout e stderr vazios e ausência do erros.log; o harness das fixtures em `tests/test_hooks.py` (ramo `elif` do erros.log) falha com qualquer erro interno não declarado. Um mutante que quebre o hook num caminho de silêncio cai nos dois.
- CI: `gh pr checks 1082` verde no head, fora `bateria (espera parecer)`, que aguarda este parecer.

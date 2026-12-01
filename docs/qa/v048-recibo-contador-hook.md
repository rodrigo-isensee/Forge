---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: c499f5491ab45aed00a4f4796a3b055014645125
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 recibo-contador-hook (PR 1082, E14.892)

- ci: c499f5491ab45aed00a4f4796a3b055014645125 verde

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

## Revalidação delta (volta 1, 01d4ac16..8371f3b7)
Domínio: `hooks/recibo.py`, `tests/test_hook_recibo.py`, 2 fixtures novas e 2 ajustadas, spec `tests/mutantes/v048-recibo-contador-hook-4.json` (M25 a M32), `docs/hooks-fixtures.md`, changelog.
- Critérios novos: turno do Stop (A1 do review, sondas S1/S2) e fonte da linha só do Bash que chama `forge-contador --quadro` (A1 da segurança); cobertos por `test_s1_*`, `test_s2_*`, `test_turno_aberto_pelo_aviso_e_medido`, `test_contador_de_outro_turno_da_rodada_vale`, `test_registro_meta_*`, `test_resultado_do_agente_*`, `test_quadro_lido_de_outra_ferramenta_*`, `test_bash_sem_o_contador_*` e as fixtures `turno-*`: passaram.
- Vermelho: `bin/forge-testes --vermelho 01d4ac16 --modulos test_hook_recibo`, saída 0, `contagem: não prova (passa na base)=30; prova (asserção)=5` (provam `test_s1_*`, `test_s2_*`, `test_turno_aberto_pelo_aviso_e_medido` e `test_quadro_lido_de_outra_ferramenta_*`; nenhum cai no HEAD).
- Local: `python3 -m unittest tests.test_hook_recibo`, 35 testes OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-recibo-contador-hook-4.json --processos 4 --base 01d4ac16` deu `base=01d4ac16452269134b8af312a8882e7595a9e5bd mb=01d4ac16452269134b8af312a8882e7595a9e5bd rev=8371f3b79a2f7c4ee5a64c5aec2a3b9e47b31173`; M25 a M32 todos `morreu`.
- Cobertura: `bin/forge-mutante --cobertura --base 01d4ac16` lista `sem mutante · hooks/recibo.py:91 · r.get('type') == 'assistant'`. Sonda minha (`for r in turno if True`, classe `HookRecibo` inteira): `sobreviveu`; a troca de `turno` por `registros` morre (M28).


## Revalidação delta (volta 2, 8371f3b7..c499f549)
- A1 (registro user meta com texto em inglês no turno deve calar) corrigido: test_texto_em_ingles_de_registro_user_meta_no_turno_cala e mutante M33 (hooks/recibo.py:91, filtro type assistant trocado por True).
- python3 -m unittest tests.test_hook_recibo: 36 testes, OK.
- bin/forge-mutante tests/mutantes/v048-recibo-contador-hook-4.json --base 8371f3b7: base=8371f3b79a2f7c4ee5a64c5aec2a3b9e47b31173 mb=8371f3b79a2f7c4ee5a64c5aec2a3b9e47b31173 rev=c499f5491ab45aed00a4f4796a3b055014645125; M25 a M33 morreram (M33 em hooks/recibo.py:91). Nenhum sobrevivente.
- Vermelho: o commit é só de teste e a base já tinha o código; forge-testes --vermelho 8371f3b7 --modulos test_hook_recibo sai "nenhum teste prova a mudança" (passa na base, esperado). A prova de que o teste falha é o mutante M33.
- Resultado: A1 fechado; sem achado aberto.

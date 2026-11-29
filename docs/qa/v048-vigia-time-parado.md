---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: ce20bff602a67168408c3ed28a0db8b0ae63c684
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 vigia time parado (HOOK-TIME-PARADO-DESATUALIZADO, E14.445)

- ci: ce20bff602a67168408c3ed28a0db8b0ae63c684 verde

CI do head conferido com `gh pr checks` (PR 1024, head `ce20bff6`): tudo `pass` fora os `skipping` de push na develop; sem falha nem pendência.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR dispensado pelo quadro (#988, #1002, #1003, #1011) sai do aviso | test_mesclado_e_a_espera_ficam_fora | marca de espera, de mesclado e `não sela` | passou (falha na base) |
| PR citado sem marca segue no aviso | test_pr_citado_sem_marca_segue_no_aviso | sem marca | passou |
| Marca em outro trecho (`;` e `·`) não dispensa | test_marca_em_outro_trecho_nao_dispensa | limite do trecho | passou (falha na base) |
| Sem quadro nada sai | test_sem_quadro_nada_sai | quadro ausente (None) | passou |

## Vermelho antes do verde
```
vermelho: base=1e2ac34505f7 head=ce20bff602a6 módulos=test_hook_vigia (restrito por --modulos)
revertidos à base: changelog.d/v048-vigia-time-parado.md, hooks/vigia.py
test_marca_em_outro_trecho_nao_dispensa · H=ok · B=falha · prova (asserção)
test_mesclado_e_a_espera_ficam_fora · H=ok · B=falha · prova (asserção)
test_pr_citado_sem_marca_segue_no_aviso · H=ok · B=ok · não prova (passa na base)
test_sem_quadro_nada_sai · H=ok · B=ok · não prova (passa na base)
```
Os dois que passam na base são testes de contenção (comportamento que a mudança preserva); morrem sob M2 e M4.

## Mutantes
```
M1 · morreu · hooks/vigia.py:697
M2 · morreu · hooks/vigia.py:712
M3 · morreu · hooks/vigia.py:703
M4 · morreu · hooks/vigia.py:711 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
```
`--cobertura --base 1e2ac345`: linhas 697, 711 e 712 cobertas (M1, M4, M2), 703 por M3; nenhuma condição mudada sem mutante.

## Testes locais
`python3 -m unittest tests.test_hook_vigia tests.test_hook_vigia_f4`: 50 testes, OK.
`tests.test_hooks` local: o sandbox não lê `/proc/3/ns/pid` e a fixture de sessão `pesado/mesma-sessao-libera` falha aqui (pid e sessão, sem relação com o vigia; o JSON dela não cita vigia). Os módulos do diff não a tocam; o `test_hooks` verde vale pela parte do CI do mesmo head (suíte 1 a 5 de 5, passou).

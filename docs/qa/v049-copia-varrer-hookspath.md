---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-hookspath
commit: 756f4759b277d0ec7c553f3c2b27073eeb3010d2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 copia varrer aceita core.hookspath exato

- ci: 756f4759b277d0ec7c553f3c2b27073eeb3010d2 verde

CI do head lido por `gh pr checks 1390`: todos os checks concluídos e verdes (suíte 1 a 10, instalação, passos, pareceres, verificações longas, catraca, teto de pulados), fora `bateria (espera parecer)`, que espera este parecer. Suíte e mutação não rerrodadas aqui.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| core.hookspath com valor único `.githooks` não impede o `sairia` | `test_hookspath_githooks_exato_sairia` | valor exato aceito | passou (cai na base) |
| Outro valor, `.githooks/../x`, `.githooks-x`, `./.githooks`, `.githooks/`, maiúsculas, espaço, dois valores (inclusive iguais) ficam (A7) | `test_hookspath_fora_do_valor_exato_fica` | vizinhança do valor exato | passou |
| Demais chaves fora da lista seguem ficando | `test_a7_config_fora_da_lista_fica_antes_de_qualquer_git` | lista positiva | passou |
| Hook da cópia nunca roda no varrer nem no limpar | `test_a7_hook_da_copia_nunca_roda_*` | execução de hook | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 261ce0da1f648e0b506a8b01873b46e476ecdf30 --modulos test_forge_copia_varrer`, saída 0:
- `test_hookspath_githooks_exato_sairia · H=ok · B=falha · prova (asserção)`
- `test_hookspath_fora_do_valor_exato_fica · H=ok · B=ok · não prova (passa na base)`: esperado, é guarda de afrouxamento: a base já recusa todo hookspath, o teste impede que o afrouxamento vaze (provado pelos mutantes).
- `contagem: não prova (passa na base)=39; prova (asserção)=1`

## Mutação (log oficial do Controlador)
`/root/.forge-contrib/mutante-1390.log`, rev 756f4759b277: cinco mutantes mortos, nas linhas 527, 529, 533 (três) de `bin/forge-copia`. Cobrem a troca da igualdade do valor, a aceitação de qualquer valor e a de lista com mais de um valor. A lista cobre as linhas de guarda mudadas no diff (condição `chave == "core.hookspath"` e a condição `ganchos != [GANCHOS_DO_FORGE]`).

## Revisão do diff
Sem achados: a varredura continua blindada com `core.hooksPath=/dev/null` (nada roda); o escopo restringe-se a `local` e `worktree`; valor comparado como lista, então dois valores iguais ficam. Fluxo feliz e erros de config ilegível seguem cobertos pelos testes existentes. Sem UI: acessibilidade n/a.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-forge-testes-mapa-mutante
commit: 40942ad472852fc27ba701ddda43203f2df5a634
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, mudar o forge-mutante roda os testes do forge-abrir-pr (PR 1896, E1.4233)

- ci: 40942ad472852fc27ba701ddda43203f2df5a634 verde

## Parecer
**Aprovado**, sem achados. A regra de `bin/forge-mutante` no mapa do `bin/forge-testes` ganha dois módulos que executam o script real. Só entra teste no plano, nenhum sai.

afrouxamento real: não. Os planos dirigido e de corte local de antes estão contidos nos de agora, e a única asserção com valor trocado ficou mais exigente (dois módulos a mais na lista).

### Os dois módulos que entraram
Os dois cabem na regra. O `bin/forge-abrir-pr:75` roda o `forge-mutante --conferir` por subprocesso, e nenhum dos dois módulos cita o caminho `bin/forge-mutante`, por isso ficavam fora do plano.

- `test_forge_abrir_pr`: afirma a linha `mutante:` que vem da saída do script real.
- `test_abrir_pr_create_sem_dica`, que não estava na instrução: herda o `Repo` do módulo acima e chega ao `gh pr create`, etapa posterior à conferência dos mutantes. Entrada correta.

### Os três que ficaram fora
| Módulo | Motivo do PR | Conferência, por leitura |
|---|---|---|
| `test_diario_mutantes_prazo` | usa um `forge-mutante` falso | procede: grava o falso em `bin/` da pasta temporária |
| `test_suite_partes` | lê os workflows e usa um falso | procede: o passo do diário roda com o falso, e o resto lê o texto dos workflows |
| `test_catraca` | carrega o script real, mas não cabe no corte | procede: são 553 testes, e o corte já soma 545 de 1.000 |

Os três citam o caminho e seguem no `--afetados`; o CI roda todos.

### Custo no corte local
Cabe. Medido nos dois lados com as funções do próprio script:

| Plano de `bin/forge-mutante` | Antes | Depois |
|---|---|---|
| dirigido | 1.211 | 1.292 |
| corte local, com o teste de custo | 464 | 545 |

- O limite do corte é 1.000 testes, e nenhum módulo perdeu a vaga.
- Pelos pesos medidos no CI (`tests/pesos-d4.json`), os dois somam 38 s de processo (36,5 e 1,8) sobre cerca de 358 s dos módulos do corte que têm peso, perto de 11% a mais.
- Os mais de 165 s do PR são da máquina carregada: na hora deste review, a carga era 31 em 4 núcleos. Não repeti essa medição.
- O custo só pesa em quem muda o `forge-mutante`, e o PR diz como reverter.

### Valor esperado trocado
`Execucao.test_arquivo_mapeado_renomeado_inclui_os_modulos_do_caminho_antigo`, apontado pela catraca: a troca é legítima. O repositório de brinquedo cria os dois módulos novos, e a lista esperada ganha os dois nomes em ordem alfabética. Os nomes de antes continuam todos, inclusive o `test_sugerir`, que prova o caminho antigo.

### Provas
- Os três testes tocados pelo diff (o novo e os dois de lista exata): verdes nesta cópia.
- O teste novo confere os dois módulos nos três planos. A spec `tests/mutantes/v049-forge-testes-mapa-mutante.json` tira um módulo por vez da regra, e o job de mutação dela está verde no CI.
- Catraca local contra a base: rc=0, só com o aviso do valor esperado acima.
- Suíte: a do CI, verde no `commit:`. Não a rodei de novo.

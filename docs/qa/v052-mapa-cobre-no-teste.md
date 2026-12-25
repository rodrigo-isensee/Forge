---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: 0e7c9eb2998ed1818951fa5c88eb5dbf694df31f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-25
---
# QA: v052, o módulo de teste declara em `COBRE` o que cobre (E900.100, PR 1746)

- ci: 0e7c9eb2998ed1818951fa5c88eb5dbf694df31f verde

Check-runs do commit lidos pela API: suíte nas 10 partes, `bateria (python 3.14)`, `catraca`, teto de pulados e os 4 jobs de mutação do diff, todos com sucesso.

## Achados

- A1 (recomendado) tests/test_testes_tocados.py:1394 · No `--afetados` de diff em módulo de teste (2.425 testes, roda 27) o corte tira a `CobreDeclarado`: `COBRE` com caminho errado passa no envio local e só o CI acusa. Sugestão: somá-la a `VARREDURAS`.
- A2 (recomendado) bin/forge-testes:12 · Quem escreve teste não recebe o formato: `--help` sem `COBRE`, aviso sem a forma da tupla, e a falha diz só "COBRE malformado" ou o caminho, sem o motivo. Dar a forma `COBRE = ("bin/x",)` no texto de uso e na mensagem.
- A3 (recomendado) bin/forge-testes:1799 · Acima de 1.000 testes, o módulo que só entra por `COBRE` é cortado; o aviso lista o nome dele, mas não diz que a declaração não o segura (fala só do arquivo mudado e da regra do mapa). Dizer isso no aviso e no `--help`.

## Perguntas do pedido

**Quem escreve teste novo entende como declarar e o erro que recebe?** Em parte. O formato está no comentário do script e na entrada do changelog; o texto de uso não o cita. O erro nomeia o módulo e o caminho, sem dizer o que se esperava (A2). Ficam em silêncio, por não serem uma atribuição de `COBRE`: o nome escrito errado e o `COBRE` importado de outro módulo.

**O plano de hoje fica igual?** Sim. Comparei o script da base com o do head na mesma árvore, em 596 caminhos, nos três planos (padrão, caminho pedido sem mapa e `--afetados`): nenhuma diferença. Nenhum módulo declara `COBRE` hoje.

**O limite de tamanho do `--afetados` é dito a quem usa?** O limite e os módulos cortados, sim; o efeito sobre a declaração, não (A3). Medido em cópia de brinquedo: com `bin/forge-check` no diff, o módulo declarante entra no plano, sai no corte e aparece entre os cortados.

**Cada guarda tem mutante que cai pelo motivo certo?** Sim. `bin/forge-mutante --cobertura --base` saiu 0, com todas as condições mudadas declaradas, e a mutação do CI passou neste commit. Li cada troca contra o teste declarado. Uma ressalva: o mutante de `bin/forge-testes:551` descrito pelo byte nulo também solta o erro de sintaxe, então cai já pelo texto que o `ast` não lê; a parte do byte nulo não fica isolada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A declaração soma ao plano sem importar o módulo | `Cobre.test_o_declarado_soma_ao_plano_do_caminho_com_regra_sem_rodar_o_modulo` | caminho com regra | passou |
| Sem regra, vale como regra só em `bin/`, `hooks/` e `scripts/` | `Cobre.test_sem_regra_a_declaracao_vale_como_regra_em_bin_hooks_e_scripts` e `test_fora_das_tres_pastas_e_na_excecao_da_convencao_segue_a_suite_completa` | fora das pastas, exceções | passou |
| Caminho pedido sem mapa | `Cobre.test_o_caminho_pedido_sem_mapa_roda_quem_o_declara` | arquivo sem regra | passou |
| Malformado entra em todo plano | `Cobre.test_o_malformado_entra_em_todo_plano_e_nao_vale_como_regra` | 12 formas erradas | passou |
| Só a atribuição declara | `Cobre.test_so_a_atribuicao_declara` | vazio, comentário, leitura | passou |
| Quem importa o declarante vem junto | `Cobre.test_quem_importa_o_declarado_vem_junto_no_plano_do_hook` | hook | passou |
| Todo caminho declarado existe | `CobreDeclarado` (2 testes) | caminho ausente, pasta, absoluto, fora da raiz | passou no CI (local: A1) |

## Cenários e resultado real

Vermelho antes do verde (`bin/forge-testes --vermelho`, head local com só o parecer de review depois do `commit:`):

```
vermelho: base=7d1369bd8116 head=e28dd6678e1c módulos=test_mapa_calculado,test_testes_tocados.CobreDeclarado (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-mapa-cobre-no-teste.md, docs/reviews/v052-mapa-cobre-no-teste.md
contagem: não prova (passa na base)=10; prova (API ausente)=2; prova (asserção)=5
rc-do-vermelho=0
```

Dos 9 testes novos, 7 provam. Os 2 que passam na base guardam o que a base já fazia (exceção e leitura sem atribuição) e têm mutante. Uma rodada anterior com os dois módulos inteiros terminou com `não prova (passa na base)=262; prova (API ausente)=2; prova (asserção)=5; pulado=1`; a repetição dela estourou o prazo de 590 s que eu dei e não conta.

## Afrouxamento

afrouxamento real: não. Nenhuma regra, teste ou guarda sai, os planos de hoje são idênticos aos da base e a declaração só soma módulos. O plano local de um caminho sem regra pode passar de completo a dirigido quando um teste o declara, o mesmo efeito de uma linha nova no mapa; a suíte inteira segue no CI do PR.

Não cumprido, por ordem: `forge-check pr --previo`.

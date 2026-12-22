---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-heredocs-teto-cpu
commit: ceb333676a7d26db2a6fe5b6891f2c8bc7d26557
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049-heredocs-teto-cpu (E1.3278)

Conserto: o teste de heredocs passava do teto de 3,0 s de CPU no CI; o autor reduziu o custo do hook de conformidade sem mexer no teto. Diff testado: `hooks/_comum.py`, `hooks/conformidade.py`, `hooks/parecer.py`, o teste novo, três specs de mutantes novas e o realinhamento de três specs antigas.

- ci: ceb333676a7d26db2a6fe5b6891f2c8bc7d26557 verde
Lido de `gh pr checks 1650` no head: tudo concluído e verde (suíte 10 partes, teto de pulados, instalação, mutação das specs do diff, árvore provada), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.

## Critério → teste → resultado
Sem especificação de UX nem `CA-n`: o pedido é conserto. As obrigações são as do brief.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O veredito do filtro é igual ao do laço inteiro, caminho a caminho | `FiltroDasRegras.test_o_filtro_decide_como_o_laco_inteiro` (9 caminhos, dentro e fora do Forge, com o controle dos barrados) | arquivo solto, regra com `quem`, `so_forge`, fora da raiz, home, cópia principal | passou |
| O filtro só pula o que nenhuma regra acha | `FiltroDasRegras.test_o_filtro_so_pula_o_que_nenhuma_regra_acha` | âncora e trecho de cada tipo de regra | passou |
| `so_forge` fora do Forge não entra no filtro | `FiltroDasRegras.test_so_forge_fora_do_forge_nao_entra_no_filtro` | manifesto ausente | passou |
| `.forge/versao` lido uma vez por decisão | `LidoUmaVezPorDecisao.test_raiz_e_projeto_le_o_disco_uma_vez_por_guarda` | decisão nova lê de novo | passou |
| Alvos da escrita não resolvidos duas vezes | `LidoUmaVezPorDecisao.test_pastas_do_curinga_sem_os_alvos_resolve_e_com_eles_nao` | com e sem `alvos` | passou |
| Medida e teto do teste de heredocs iguais | `git diff 972c636db..HEAD -- tests/test_hooks.py` vazio (0 linhas) | teto de 3,0 s | passou |
| 18 mutantes mortos | jobs do CI da mutação, no mesmo sha (abaixo) | uma guarda por linha | passou |
| 4 mutantes antigos (3 arquivos de spec) realinhados sem enfraquecer | leitura do diff das specs (abaixo) | mesmo `para`, mesma lista de testes | passou |

## Vermelho antes do verde
Rodado por mim, `bin/forge-testes --vermelho 972c636db --modulos test_hook_conformidade_custo`:

```
vermelho: base=972c636db54f head=ceb333676a7d módulos=test_hook_conformidade_custo (restrito por --modulos)
revertidos à base: changelog.d/v049-heredocs-teto-cpu.md, hooks/_comum.py, hooks/conformidade.py, hooks/parecer.py
tests.test_hook_conformidade_custo.FiltroDasRegras.test_o_filtro_decide_como_o_laco_inteiro · H=ok · B=erro · prova (API ausente)
tests.test_hook_conformidade_custo.FiltroDasRegras.test_o_filtro_so_pula_o_que_nenhuma_regra_acha · H=ok · B=erro · prova (API ausente)
tests.test_hook_conformidade_custo.FiltroDasRegras.test_so_forge_fora_do_forge_nao_entra_no_filtro · H=ok · B=erro · prova (API ausente)
tests.test_hook_conformidade_custo.LidoUmaVezPorDecisao.test_pastas_do_curinga_sem_os_alvos_resolve_e_com_eles_nao · H=ok · B=erro · prova (exceção)
tests.test_hook_conformidade_custo.LidoUmaVezPorDecisao.test_raiz_e_projeto_le_o_disco_uma_vez_por_guarda · H=ok · B=falha · prova (asserção)
contagem: prova (API ausente)=3; prova (asserção)=1; prova (exceção)=1
```
Os cinco testes provam; nenhum cai no head. Os três do filtro provam só por API ausente na base (o método é novo): a equivalência de veredito se prova pelo teste de comparação com o laço inteiro, que roda no head e compara com o caminho longo do mesmo código (`alguma_regra_alcanca` forçado a True).

## Mutação
Os 18 mutantes (8 + 8 + 2, specs `tests/mutantes/v049-heredocs-teto-cpu.json`, `-2` e `-3`, pedido `v049-heredocs-teto-cpu`) valem pelo job do CI no mesmo sha, todos `pass`: `mutação (specs do diff)` da spec principal (24 s), `-2` (32 s) e `-3` (16 s); mais `mutação (lista das specs)`. Nada rodado de novo à mão, como o brief manda.

Cobertura por linha de guarda (`bin/forge-mutante --cobertura --base 972c636db`): toda condição Python mudada em `hooks/conformidade.py` (linhas 2261, 2302 a 2310, 2354, 2582, 3351, 3359) e em `hooks/parecer.py` (503, 521) lista ao menos um mutante declarado; nenhuma linha de guarda fica sem mutante. Os decoradores `lru_cache` e o `tuple(achados)` do `_comum.py` não são condição; conferi à mão que o resultado guardado é imutável: `varrer_comentarios` devolve `frozenset` e os três chamadores de `heredocs` só leem (iteram, indexam, passam adiante), sem `append`.

## Specs antigas realinhadas
`gh-merge-admin.json`, `v0480-graphql-ilegivel-4.json`, `v0481-f1p2-c1b2-3.json`: só o campo `de` muda, para o texto novo da linha (`Path(x).name` virou `nome_do_caminho(x)` em `parecer.py`, e a linha de `opaco or real.name` foi reformatada em `conformidade.py`). Os campos `para` e `testes` ficam iguais, e o mutante continua trocando a mesma guarda pela mesma forma enfraquecida; passam no CI. Nada enfraquecido.

## Janela de carga
Sem medida de CPU local por mim: o cgroup desta máquina não expõe `cpu.pressure`, e a prova de custo é o CI (1,79 s na forma mais cara, contra o teto de 3,0 s, dito no pedido). Esta rodada não mediu velocidade; o parecer não afirma o número, só que o teste do orçamento e o teto ficam intactos e verdes no CI do head.

## Resultado
Aprovado. Nenhum defeito, nenhum bug aberto.

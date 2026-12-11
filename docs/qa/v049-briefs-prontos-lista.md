---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-briefs-prontos-lista
commit: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 (E1.1521, PR 1398, peça B1 das vagas cheias: lista de briefs prontos)

Diff `34899e71..7bb3f7e8` lido: `bin/forge_estado.py` (`briefs_prontos`, `gravar_briefs_prontos`, `lista_de_briefs`, +42), `tests/test_forge_estado_briefs.py` (13 testes, commit `a881f873` antes do código `ada9ba84`), specs `tests/mutantes/v049-briefs-prontos-lista.json` e `-2.json` (9 mutantes), uma linha no MAPA de `bin/forge-testes`, fragmento de changelog. Nada ligado no `bin/forge-check`. Sem suíte nem mutação rodadas por mim, por ordem do brief.

- ci: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6 verde

`gh pr checks 1398` no head 07ad30f2 (run 48862335645, headSha conferido): todos concluídos e verdes (suíte em 10 partes, instalação, catraca, teto de pulados, árvore provada), fora `bateria (espera parecer)`, pendente até este parecer.

## Revalidação (head 07ad30f2, merge da develop, E1.1587)
`forge-check parecer delta` lista só `bin/forge-testes`, e o diff mostrado é o que a develop trouxe (outros módulos no MAPA). A linha do PR, `"test_forge_estado_briefs"` no MAPA, segue lá (1 ocorrência). `git diff 7bb3f7e8 HEAD` em `bin/forge_estado.py`, `tests/test_forge_estado_briefs.py` e nas duas specs de mutantes: vazio, então os 9 mutantes e os 13 testes da rodada anterior valem sem rerrodar. Parecer anterior (7bb3f7e8) mantido; sem achado novo.

## Achados
- A1 (recomendado) bin/forge_estado.py:147 · a ordem do selo (`selados.sort`) e o "último selo vale" (:142) não têm mutante; só `test_5_*` os guarda. Somar dois mutantes (sort removido; selo novo que não substitui o antigo) numa spec futura.

## Critério → teste → resultado
| Critério (desenho B1) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Selo de pedido aberto vira item | `test_1_selo_de_pedido_aberto_vira_item` | n/a | passou (CI) |
| Conferida da etapa depois do selo tira o item; antes do selo não tira | `test_2_entrega_conferida_...`, `test_2_conferida_antes_do_selo_...` | ordem selo/conferida | passou (CI) |
| Brief disparado sai (par caminho+sha; item que não é objeto é ignorado; mesmo caminho com outro sha fica) | `test_3_brief_disparado_sai` | lixo na lista, sha diferente | passou (CI) |
| Nome fora da forma segura fica fora (`../`, `-x`, `a/b`) | `test_4_nome_fora_da_forma_segura_fica_fora`, `test_4_ar14_selo_lido_igual_...` (12 linhas contra `BRIEF_SELADO`) | caixa alta no hash, 63 hex, espaço final, hora de 1 dígito | passou (CI) |
| Conferida lida igual à do forge-check (AR-14) | `test_ar14_conferida_lida_igual_a_do_forge_check` | 39 hex, maiúscula, prefixo, resto da linha | passou (CI) |
| Ordem do selo entre pedidos; religado vale o último selo | `test_5_ordem_...`, `test_5_selado_de_novo_...` | n/a | passou (CI) |
| Gravação atômica, 0600, versão, `gravado_em` inteiro, teto de 64, sem temporário sobrando | `test_6_grava_atomica_0600_...` (70 itens) | 64/65, modo | passou (CI) |
| Grava pelo `gravar_privado`; sem pasta de estado ou sem caminho, nada | `test_6_grava_pelo_gravar_privado`, `test_6_sem_a_pasta_...` | pasta ausente, `None` | passou (CI) |
| Lista ao lado do `agentes.json`; sem estado, `None` | `test_nome_ao_lado_do_agentes_json` | sem estado | passou (CI) |

Os seis casos do desenho (selado, conferida, disparado, nome inseguro, ordem, gravação) têm teste. O desvio `historicos` como par (linhas, entregue) é coerente: o `entregue` injetado deixa o módulo sem git, e o AR-14 amarra as duas regex ao `forge-check` por teste de equivalência, então as constantes duplicadas não divergem sem derrubar teste. Gravação privada 0600 com teto 64 e nome seguro por `NOME_SEGURO_DE_BRIEF.fullmatch`: conferidos no código e nos testes.

## Vermelho antes do verde
Os testes entraram em `a881f873`, antes do código (`ada9ba84`). Não rerrodei `forge-testes --vermelho` (sem suíte, por ordem do brief); a ordem dos commits é a evidência, e o CI do head está verde.

## Mutação (saída do Controlador, `/root/.forge-contrib/mutante-1398.log`, rc=0, rev=7bb3f7e8f8b1)
```
M1 · morreu · bin/forge_estado.py:140
M2 · morreu · bin/forge_estado.py:143
M3 · morreu · bin/forge_estado.py:144
M4 · morreu · bin/forge_estado.py:148
M5 · morreu · bin/forge_estado.py:154 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M6 · morreu · bin/forge_estado.py:159
M7 · morreu · bin/forge_estado.py:161
M8 · morreu · bin/forge_estado.py:159 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M9 · morreu · bin/forge_estado.py:140
```
9 de 9 morreram, nenhum sobrevivente. M5 e M8 "(erro)" não bloqueiam: pela regra do QA, erro do teste sob o mutante com o controle verde mata. O erro é a própria mudança de comportamento. Em M5 (`None if False else lista_de_prs.with_name`) e em M8 (`caminho.parent` sem o teste de `None`), a produção levanta `AttributeError` com `None`, onde o original devolve `None` ou não grava, e o teste exercita justamente essa entrada. Não é falha de carga nem de preparo. Correção necessária: nenhuma.

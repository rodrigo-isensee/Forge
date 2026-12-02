---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-resto
commit: bef1b4b70a0ace6ed2cf6c66304a0e1311bca3ed
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 F5 limite de 150 linhas no texto do PR (E14.1214, PR 1122)

- ci: bef1b4b70a0ace6ed2cf6c66304a0e1311bca3ed verde

`gh pr checks 1122` no head: todos os checks verdes (suíte 1/10 a 10/10, python 3.14, instalação, catraca (conferência), pareceres, passos). Só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo. Fila do GitHub na hora do envio: 0 runs na fila, 6 em andamento (menos de 3 esperando).

## Achados
- A1 (recomendado) tests/test_catraca.py:2681 · Falta teste de `violacoes_do_tamanho` com `teto: excedido, 151 linhas,` sem motivo (malformada): a regex compartilhada a recusa (provado à mão e em test_forge_tamanho), mas a catraca não a exercita.
- A2 (recomendado) .github/workflows/catraca.yml:61 · PR para base diferente de develop fica fora do limite só pelo `if: github.base_ref == 'develop'` do passo; nenhum teste prende essa condição. Vale pela decisão do dono (só a develop); cartão para travar a condição.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| F5: 151 sem a linha barra, 150 passa | test_151_sem_a_linha_barra_e_150_passa | exatamente 150 (passa) e 151 (barra) | passou |
| F5: linha válida passa e imprime a exceção | test_linha_valida_passa_e_imprime_a_excecao | n = medido | passou |
| F5: imprime a linha que cobre, não a menor | test_imprime_a_linha_que_cobre_o_medido_e_nao_a_menor | n menor e n igual juntos | passou |
| F5: n menor que o medido barra | test_linha_com_numero_menor_que_o_medido_barra | n = 150 com 151 medido | passou |
| F5: só testes passa | test_so_testes_passa | 500 linhas de teste | passou |
| F5: git que falha barra (falha fechada) | test_git_que_falha_vira_erro_de_git | base inexistente | passou |
| F5: o modo pr-texto soma o tamanho com o corpo do PR | test_modo_pr_texto_soma_o_tamanho_com_o_corpo_do_pr | rc 1 sem linha, rc 0 com ela | passou |

`python3 -m unittest tests.test_catraca.TamanhoNoTextoDoPr`: 7 testes, OK.

## Bordas
- Exatamente 150: passa, sem saída (teste 1). 151 barra.
- Linha `teto: excedido` malformada (sem motivo, sem vírgula, com crase, número menor): `tem_motivo` devolve False em todas, então a catraca barra; um número enorme vale (n >= medido), como já era. Coberta no módulo da regex; sem teste na catraca (A1).
- PR para outra base: o passo `pr-texto` só roda com `github.base_ref == 'develop'`; homolog e main não são medidos, como a decisão do dono pede (A2).
- Ramo `next(...)` da exceção usada: só é alcançado quando `recusa` é None com total acima do teto, ou seja, `tem_motivo` verdadeiro; não levanta StopIteration.

## Mutantes (`bin/forge-mutante tests/mutantes/v048-f5-tamanho-resto.json`, saída 0)
```
forge-mutante: pedido=v048-f5-tamanho-resto rev=bef1b4b70a0a spec=e2410f71...c010
M1 · morreu · tests/catraca.py:2476
M2 · morreu · tests/catraca.py:2476
M3 · morreu · tests/catraca.py:2125 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M4 · morreu · tests/catraca.py:2129 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M5 · morreu · tests/catraca.py:2132 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M6 · morreu · tests/catraca.py:2134
```
Cobertura (`--cobertura --base e0e251db...`): as 4 condições novas (linhas 2125, 2129, 2132, 2134) têm mutante declarado; a rodada acima os provou. A condição do corpo em `_main` (linha 2476) tem M1 e M2.

M3, M4 e M5 morreram por erro, não por asserção: isso prova a guarda. Sob cada mutante o código muda de comportamento observável, levanta exceção onde devia retornar ou levantar `ErroDeGit` (M3: `numstat` None cai em `AttributeError`; M4: com 150 sem exceção o `next()` levanta `StopIteration`; M5: com a recusa ignorada, idem). O teste declarado falha por isso e passa sem o mutante (o controle verde da ferramenta). A ressalva: M4 e M5 morrem pelo mesmo efeito colateral do `next()`, então o teste não distingue "barrou errado" de "estourou"; ambos reprovam o PR, o que é o que se quer proteger.

Vermelho antes do verde: os testes novos exercitam a função `violacoes_do_tamanho`, que não existe na base (`AttributeError` na base); a prova por mutação acima cobre o comportamento. Não rodei `forge-testes --vermelho`; o item fica com o PQ do autor.

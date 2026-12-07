---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-guardas-1267
commit: 6da4b62d04ddfd71dd083431713d04caea35974a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (E1.708, PR 1279)

Gatilhos: controle do Forge (guarda `so_pareceres_depois` da conferência da entrega, teste e spec de mutantes)

## Escopo lido
Diff `6783ca1b..6da4b62d`: `tests/mutantes/v049-mutante-guardas-1267.json` (M1, M2), `tests/test_entrega_ancestral_pareceres.py:276-294` (classe `SoPareceresDepois`), `changelog.d/v049-mutante-guardas-1267.md`. `bin/forge-check` sem mudança; guarda lida em `bin/forge-check:3930-3945` e `e_ancestral` em `bin/forge-check:2719`.

## Conclusão
- O teste não afrouxa nada: só acrescenta uma classe; nenhuma asserção existente muda, sem `skip`, `expectedFailure` nem variável de ambiente que decida o que testa.
- Não mascara falha aberta: cada teste tem um controle positivo (o X da branch com parecer depois vale) e o negativo no ramo de falha da guarda; o `False` esperado vem só da guarda mirada, não de erro do git nem de fixture quebrada (o controle no mesmo fixture dá `True`).
- A spec só declara o que a ferramenta aplica: `de` de M1 (`bin/forge-check:3934`) e de M2 (`bin/forge-check:3938`) ocorrem uma vez cada no arquivo; `forge-mutante --conferir --base` confirma o trecho no lugar.
- Os dois mutantes morrem, cada um só pelo seu teste declarado (aplicados à mão numa cópia descartável, porque o `forge-mutante` recusou rodar com a máquina acima do teto de carga): M1 derruba só `test_x_fora_da_historia_do_head_nao_vale` (com `if False:`, `fora..head` só traz o parecer e a guarda devolveria `True` para um X fora da branch); M2 derruba só `test_sem_commit_depois_de_x_nao_vale` (com `x..x` vazio o laço não roda e devolveria `True`).
- CI do head 6da4b62d verde em todos os checks exigidos (suíte 10/10, baterias, instalação, catraca); só `bateria (espera parecer)` pendente, que espera este parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O ramo `cod` do `rev-list` (git que falha) segue sem mutante próprio; fora do escopo desta etapa. Ferramenta de varredura de segredos ausente do PATH (lacuna; o diff é só teste e JSON, sem credencial).

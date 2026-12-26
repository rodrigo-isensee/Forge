---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promocao-ajustes
commit: 77d5a30e9e2e644f16d5464091ea13a873174b53
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049-atalho-promocao-ajustes (PR 1823, E1.4011, corte K4)

- ci: 77d5a30e9e2e644f16d5464091ea13a873174b53 verde

## Parecer
Aprovado, sem achados. Li o diff inteiro de `6e37dfceb` a `77d5a30e9`, um commit só. Os quatro ajustes pedidos nos pareceres do PR 1820 estão no código.

### Pontos do brief
| Ponto | Resultado | Evidência |
|---|---|---|
| Teto de 60 s no laço | cumprido; o fechar segue com o que sobra de `FORGE_LIMPEZA_TETO` | `scripts/jarvis:239` e `:187`; com 300 no lugar de 60, `test_toda_promocao_tem_teto` cai |
| Valor trocado em `test_toda_promocao_tem_teto` | legítimo: 300 virou 60 porque o requisito mudou; a comparação segue exata | só a constante mudou; a conferência do fechar é a mesma |
| Valor trocado em `test_outra_limpeza_com_a_trava_fica_para_a_proxima` | legítimo: a última linha do registro mudou de formato; o código 2 segue exigido no fim da linha | as outras quatro conferências do teste não mudaram |
| Laço com a `forge-copia` de verdade | prova o laço, não o fechar: o `claude` falso anota na própria saída se o modelo existe, e o fechar só vem depois | sem a chamada do laço, `test_o_laco_promove_com_a_sessao_ainda_aberta` cai |
| Registro que não cresce | cada passada regrava o arquivo com até 19 linhas antigas, a saída atual e a linha nova | três mutantes meus caem: sem o corte de 19, sem o histórico e só acrescentando ao arquivo |

### Conferido à mão
- `tests.test_jarvis_promove_dependencias`: 16 testes verdes no head, em 25 s.
- Cinco mutantes numa cópia descartável, todos mortos: os dois do laço (sem a chamada e com o teto de 300 s) e os três do registro da tabela.
- `bash -n` e `shellcheck` sem apontamento em `scripts/jarvis`.

### Observações, sem pedido de mudança
- A passada morta pelo fechar da sessão não deixa linha no registro, porque o sinal vai ao grupo inteiro. O histórico anterior fica, pois é gravado antes de a ferramenta rodar. Conclusão de leitura, não reproduzida. Não afeta o critério de reversão, que lê o código 124 do teto.
- Se 60 s não bastarem para uma espera, cada passada recomeça a conferência do zero e só o fechar pode promovê-la. O corpo do PR já declara que isso não foi medido e o usa como critério de reversão.

### Checklist
- **Tamanho (H1).** `scripts/jarvis`: 10 linhas somadas e 5 retiradas; dentro do teto.
- **Mutantes.** As duas specs do item estão verdes no CI do sha revisado. O corpo do PR ainda diz que a prova é esse job: atualizar com o resultado antes do merge.
- **Documentação.** README e fragmento do changelog batem com o código.
- **Suíte.** Lida no CI, não rodada à mão.

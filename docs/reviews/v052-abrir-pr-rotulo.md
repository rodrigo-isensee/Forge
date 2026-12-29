---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-rotulo
commit: ce2769fbb8da64fec126579dff462ebbc2337857
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a linha Rótulo do corpo do PR sai da catraca (PR 1956, E900.774)

- ci: ce2769fbb8da64fec126579dff462ebbc2337857 verde

## Parecer
**Aprovado, sem achados.** A linha escrita bate com o que a catraca do modo `regras` acusou, e a catraca que falha não vira `sem afrouxamento real`.

afrouxamento real: não. O diff só troca texto do corpo do PR. As conferências da abertura são as mesmas, a catraca não está no diff e o CI segue exigindo o rótulo do dono antes do merge. Nenhum teste, asserção ou mutante saiu.

### A linha bate com a catraca?
Sim. Além dos testes, chamei `rodar_catraca`, `linha_do_rotulo` e `com_rotulo` do head com uma catraca falsa que devolve cada tipo de saída, com as mensagens montadas pelas funções da catraca real:

| Saída da catraca | Resultado |
|---|---|
| código 0, sem linhas ou só com aviso | `sem afrouxamento real (catraca)` |
| arquivo protegido, com código 1 ou o de espera | espera o dono, com o nome do arquivo |
| arquivo protegido e teste apagado | espera o dono, com os dois nomes |
| código 1, sem linhas ou só com linhas `catraca:` | falta; o marcador fica |
| custo, sozinho ou junto de arquivo protegido | falta; o marcador fica |
| queda de contagem sem teste apagado que a explique | falta; o marcador fica |

A catraca que levanta exceção encerra o comando antes do `gh`, como antes. A linha gerada nunca começa por `Rótulo: DECISÃO DO DONO`, a forma que a catraca lê como decisão.

### O marcador e o modelo podem se separar?
Não em silêncio. `test_o_marcador_e_a_linha_do_modelo` exige que a constante do código seja o texto esperado e que ele apareça uma vez em `.github/pull_request_template.md`. Mudar só um dos dois derruba o teste.

### Alguma recusa saiu ou mudou de ordem?
Não. As faltas do modo `regras` seguem antes das do `pr-texto`, e depois vêm o remoto e o conflito. O `pr-texto` agora lê o corpo já preenchido, o mesmo que vai ao `gh`. Isso não cala nenhuma regra dele: o marcador também não casava com a conferência do rótulo declarado, e as duas linhas novas não casam.

### Testes e CI
- `tests.test_abrir_pr_rotulo_do_modelo`: 10 testes, OK. `tests.test_forge_abrir_pr`: 77 testes, OK. Rodados no head, um módulo por vez.
- CI do head: concluído e verde, com as 10 partes da suíte, a instalação, a mutação e a catraca. Só resta pendente `bateria (espera parecer)`.
- Mutação: não a rodei nem li o veredito de cada mutante. A prova é o passo `forge-mutante da spec (mutante sobrevivente reprova)`, concluído com sucesso no head. O comando só sai com 0 se todos morreram ou são equivalentes declarados, e `tests/mutantes/v052-abrir-pr-rotulo.json` não declara equivalente.

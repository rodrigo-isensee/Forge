---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ameacas-nao-e-parecer
commit: d4fd43c997b758b5a5d50316bde042e1383b03c8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: PR 2054, modelo de ameaças declarado não é cobrado como parecer (E900.1498)

Base-sha `8e2891ce57738ff8fe74b3b33b717bbfbddc68e8`. Pedido fictício e pasta temporária; nenhum pedido, parecer ou modelo de ameaças de verdade foi gravado ou mudado.

- ci: d4fd43c997b758b5a5d50316bde042e1383b03c8 verde

afrouxamento real: não. A recusa de parecer não conferido segue para o que é ou parece parecer. Perde-se uma recusa de efeito colateral, medida abaixo: com um parecer conferido na branch, o modelo declarado no brief passa mesmo reescrito ou encurtado depois que a segurança o gravou (a develop recusava). Sem parecer conferido a develop já o aceitava. A declaração no brief selado é quem autoriza, e o diff segue à vista do review.

## Achados

- A1 (recomendado) tests/test_conferencia_dois_pedidos.py:1174 · o texto da classe nova cita os ataques num documento de docs/arquitetura/ que não existe no head nem em outra ref da cópia; a numeração dos casos fica sem fonte.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Modelo declarado, com e sem registro de autoria, com parecer conferido antes, passa | classe `ModeloDeAmeacasNaoEParecer` e sondas S1 a S3 | declarado no brief | passou |
| Cada caso que segue recusado | mesma classe e sondas S5, S6, S9, S14 | fora do brief, link, executável, nome parecido, linha de parecer, git que falha | passou |
| Teste novo falha na develop e passa no head | classe nova nas duas árvores | n/a | 5 de 12 falham na develop; 7 são de recusa (ver abaixo) |
| Entrega comum sai igual | sondas S7 e S8 | sem modelo de ameaças | passou |
| Afrouxamento | linha acima | n/a | respondido |

## Vermelho antes do verde

O brief limita o módulo a uma rodada no head e, na develop, à classe nova; por isso a prova foi à mão, sem `forge-testes --vermelho`: cópia do head com o `bin/forge-check` da develop.

- Head, módulo `tests.test_conferencia_dois_pedidos`: `Ran 121 tests in 322.080s`, `OK`.
- Develop, só a classe nova: `Ran 12 tests in 35.596s`, `FAILED (failures=2, errors=3)`.
- Falham pelo comportamento: o modelo declarado e o modelo com registro de autoria (`AssertionError: 1 != 0`).
- Erram por a função não existir: caminho com volta de pasta, git que falha e leitura sem escopo declarado.
- Passam na develop, porque guardam recusas que a develop já fazia: link e executável, conferido e reescrito, fora do brief, nome parecido, parecer na pasta, pasta como link e reprovado movido. A prova deles é a mutação.

## Mutação

- No mesmo head, o check `mutação (specs do diff) (tests/mutantes/v052-ameacas-nao-e-parecer.json)` passou; o `forge-mutante` local não foi rodado.
- `forge-mutante --cobertura --base 8e2891ce…`: `bin/forge-check` 4665, 4669 e 4805 saem `coberta`, sem linha descoberta.
- Mutantes meus, à mão, em cópia descartável. Mortos: a expressão da linha de parecer (4658) sem o caractere de controle, sem espaço antes da chave, sem espaço antes dos dois pontos; a busca sem `-i`; com `-I` no lugar de `-a`; a volta só pelo modo (reprovado movido); o prefixo sem barra junto com a volta sem o modo (pasta como link).
- Sobreviventes aceitos: tirar o `-a` é equivalente (com `-q`, o git ainda acha a linha no binário); o prefixo sem barra sozinho é coberto pela conferência do modo, segunda barreira.

## Sondas

- S1 · modelo declarado, sem registro, com conferido · espera: passa no head, recusa na develop · obtido: igual
- S2 · modelo declarado, registro da segurança, com conferido · espera: passa no head, recusa na develop · obtido: igual
- S3 · modelo declarado, registro de outro papel · espera: só o brief decide, passa no head · obtido: passa; develop recusa
- S4 · modelo reescrito depois do registro da segurança, declarado, com conferido · espera: passa no head (o brief decide) · obtido: passa; develop recusa
- S5 · modelo fora do brief, com e sem registro · espera: recusado nas duas árvores · obtido: recusado nas duas
- S6 · só o brief do portão declara e o autor edita o modelo · espera: recusado nas duas árvores · obtido: recusado nas duas
- S7 · entrega sem modelo e sem conferido, etapas codigo, review e pr · espera: saída igual · obtido: rc, escopo e resultado iguais
- S8 · entrega com pareceres, aceite e arquivo fora, com conferido · espera: saída igual · obtido: rc, escopo e resultado iguais
- S9 · parecer com a linha de parecer na pasta do modelo, registro da segurança, declarado · espera: recusado nas duas · obtido: recusado nas duas
- S10 · declarado, sem conferido, sem registro · espera: passa nas duas · obtido: passa nas duas
- S11 · declarado, sem conferido, com registro · espera: passa nas duas, muda o rótulo · obtido: de parecer de seguranca para declarado no brief
- S12 · modelo com linhas removidas entre commits, registro, declarado, com conferido · espera: passa no head · obtido: passa; develop recusa
- S13 · modelo criado e apagado na branch · espera: nada a cobrar nas duas · obtido: igual nas duas
- S14 · casos de recusa da classe nova (link, executável, caixa, nome parecido, conferido reescrito) · espera: recusados no head · obtido: recusados

## Limites

- As sondas de comportamento leem a etapa `codigo`; nas etapas sem brief próprio no cenário a conferência para antes do escopo, e a etapa `qa` não foi exercitada com modelo declarado.
- Durante o módulo o sandbox barrou uma saída de rede para um host do GitHub; não foi liberada e o módulo passou.

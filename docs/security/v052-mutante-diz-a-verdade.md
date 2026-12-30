---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: a774c4fdf17c13c344d3a2e069073b2339a3721c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.994 (PR 1989, volta 1)

Aprovado, com duas recomendações a corrigir antes do merge. O A1 e o A2 estão fechados: as mesmas sondas voltaram a sair com 2, como na develop. Na família inteira sobraram dois casos de borda com `--base` em que o head aceita o que a develop recusa. Nos dois, a spec inteira já aceitava na develop, por isso não bloqueiam.

Gatilhos: controle do Forge (ferramenta de mutação e catraca), CI/CD (a mutação do diff usa `--base`).

- ci: a774c4fdf17c13c344d3a2e069073b2339a3721c verde

afrouxamento real: sim, pequeno e só com `--base`, pelo A3 (várias trocas, quando um teste deixa arquivo na cópia) e pelo A4 (equivalente declarado). Nesses casos a rodada do diff deixa de ser mais rigorosa que a spec inteira. No resto, o PR só aperta. Com os dois corrigidos, não.

## Achados
- A3 (recomendado) bin/forge-mutante:1742 · Várias trocas com `--base`: os dois conjuntos rodam na mesma cópia, e o arquivo que um teste deixa muda o resultado do seguinte. Saída 2 ou 1 na develop vira 0 (reproduzido). Rodar cada conjunto, no controle e em cada par, em cópia limpa.
- A4 (recomendado) bin/forge-mutante:1979 · Equivalente declarado com `--base`: roda só os testes inteiros e perdeu a rodada só com os do diff. O que ela recusava com 2 agora sai 0 (reproduzido). Exigir que os dois conjuntos confirmem o equivalente.

## Sondas

## Detalhe dos achados
**A1 fechado, no 2986cd303.** O controle roda nos testes do diff e nos inteiros (`bin/forge-mutante:1691`). A sonda S1 do parecer anterior sai com 2, igual à develop. Teste: `test_varias_trocas_com_teste_do_diff_vermelho_sem_os_de_fora_e_controle_vermelho`.

**A2 fechado para a sonda dele, no 2986cd303.** Cada par roda nos dois conjuntos (`bin/forge-mutante:1741`), e a sonda sai com 2. Teste: `test_par_que_morre_sozinho_so_nos_testes_do_diff_e_invalido`. A variante com arquivo deixado na cópia é o A3.

**A3, severidade baixa.** Evidência: `bin/forge-mutante:1678` e `bin/forge-mutante:1742`. Quem alcança: o autor de um PR, em geral por engano, com um teste que grava na cópia. O que ganha: a mutação do diff verde num mutante que a develop recusava. Não dá poder novo a quem age de propósito: um teste que muda de resultado entre rodadas já enganava a develop. Esforço P. Dono: o autor do PR.

**A4, severidade baixa.** Evidência: `bin/forge-mutante:1979`. O caso exige teste do diff que dependa de outro de fora. A justificativa do equivalente continua escrita na spec e visível na saída. O parecer anterior disse que esta mudança só apertava: estava incompleto. Ela aperta quando um teste de fora desmente o equivalente e afrouxa quando só o conjunto do diff o desmente. Esforço P. Dono: o autor do PR.

As duas correções foram conferidas juntas numa cópia descartável: os casos do A3 e do A4 voltam a ser recusados, e o mutante e o equivalente legítimos seguem em 0. Cada uma pede teste e mutante próprios.

## A família dos vereditos
Delta lido: 7c3230e41..a774c4fdf, no domínio só `bin/forge-mutante`; e o diff inteiro da ferramenta contra a base 2f3d3289c.

| Caminho | Contra a develop |
|---|---|
| uma troca, com ou sem corte | igual |
| várias trocas, sem corte (listas iguais) | igual |
| várias trocas, com corte (listas diferentes) | só aperta, fora o A3 |
| equivalente com testes, sem corte | igual |
| equivalente com testes, com corte | aperta e afrouxa (A4) |

- Medição: a decisão da base e a do head lado a lado, com o resultado dos testes simulado em todas as combinações de passou, falhou, pulado e sem registro. Várias trocas com corte: 65.536 combinações, nenhuma recusada na base e aceita no head. A simulação não modela arquivo deixado na cópia; o A3 veio das sondas reais.
- Sondas reais: 12 specs de brinquedo em repositórios descartáveis, na base e no head, com `--base` e com a spec inteira.
- Condição editada, isenta, log de prova e sinal: sem mudança de decisão desde o parecer anterior.
- Specs e testes antigos editados no PR: mudam a âncora do trecho ou o caso que deixou de existir; nenhuma guarda perdeu o mutante.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests/test_mutante_diz_a_verdade.py` (21 testes, verdes) e as sondas acima. A suíte e a mutação são as do CI. O `gitleaks` não está no ambiente: lacuna registrada; na leitura do diff não há segredo.

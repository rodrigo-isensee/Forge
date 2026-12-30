---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: 7c3230e41007182ffc474f9cc80f0faec60a5200
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.978 (PR 1989)

Reprovado por um defeito provado. Quatro dos cinco consertos só apertam, inclusive a leitura da condição editada e a exceção declarada da isenta. No corte do `--base`, o mutante de várias trocas perdeu uma conferência que a develop faz, e um caso que saía com 2 passa a sair com 0 (A1).

Gatilhos: controle do Forge (ferramenta de mutação e catraca), CI/CD (a mutação do diff usa `--base`).

- ci: 7c3230e41007182ffc474f9cc80f0faec60a5200 verde

afrouxamento real: sim, neste head, só pelo A1 e pelo A2 (várias trocas com `--base`). Com os dois corrigidos, não. A leitura da condição editada e a isenta não afrouxam.

## Achados
- A1 (bloqueante) bin/forge-mutante:1679 · Várias trocas com `--base`: o controle roda só os testes inteiros, e a morte é decidida pelo conjunto cortado (linha 1706), que ficou sem controle próprio. Conjunto cortado vermelho sem a troca saía 2 e agora sai `morreu`, 0 (reproduzido). Rodar o controle nos dois conjuntos.
- A2 (recomendado) bin/forge-mutante:1738 · Mesma causa, em cada par sozinho: roda só com os testes inteiros. O par que morre sozinho no conjunto cortado saía 2 e agora sai 0 (reproduzido). Rodar cada par nos dois conjuntos.

## Sondas
- S1 · forge-mutante <spec de duas trocas sem efeito> --base <base>, conjunto cortado vermelho sem a troca e inteiro verde · espera: controle vermelho, saída 2 (como na develop) · obtido: morreu, saída 0

## Detalhe dos achados
**A1, severidade média.** Evidência: `bin/forge-mutante:1679` (controle) e `bin/forge-mutante:1706` (rodada que decide). O veredito supõe que o controle passou com os mesmos testes; com o corte, isso deixou de valer. Acontece quando um teste do diff depende de outro que o corte tira. Quem alcança: o autor de um PR, por engano ou de propósito. O que ganha: a mutação do diff verde no CI para uma troca que não muda nada. A spec inteira, sem `--base`, responde certo (`sobreviveu`, 1). A mesma entrada na base 2f3d3289c sai com 2.
Correção mínima: com `testes_inteiros` diferente de `testes`, exigir o controle verde nos dois conjuntos; um teste e um mutante para o caso. Conferida numa cópia descartável: a S1 volta a 2, o caso legítimo segue em 0 e os quatro testes de `CorteDosTestes` passam. Esforço P. Dono: o autor do PR.

**A2, severidade baixa.** Evidência: `bin/forge-mutante:1738`. Fica como recomendação porque a spec inteira já respondia 0 no mesmo caso, antes e depois: a referência não mudou, só o `--base` deixou de ser mais rigoroso que ela. A mesma correção, aplicada aos pares, devolve a saída 2. Esforço P. Dono: o autor do PR.

## Respostas às perguntas
**A isenta que passa a servir permite apagar condição sem mutante?** Não abre caminho novo.
- Catraca: nunca contou a isenta sem uso como falta. A condição que passava sem declaração agora pede mutante ou isenta com motivo: só aperta.
- `--cobertura`: a saída muda de 1 para 0 com a isenta presente, mas o mesmo diff sem ela saía 0 na develop e agora sai 1. A condição apagada passou a exigir motivo escrito, visível na spec e na saída, dentro do teto de isentas.
- Medição: 9.200 diffs gerados, com a análise da base e a do head lado a lado. Na catraca, nenhum caso recusado antes passou a ser aceito. Na `--cobertura` foram 127, todos já aceitos na base com menos isentas. Sem isenta nenhuma, zero nos dois.
- Por construção: os pares são os mesmos da base, e a falta só cresce (`bin/forge-mutante:975`).

**Os outros consertos.** Conta de prontos e sinal: mudam o texto e a limpeza; a saída segue de parada, sem prova. Log de prova: as recusas são as mesmas, muda a orientação. Equivalente declarado com `--base`: roda com mais testes, só aperta.

**Texto público.** Título, descrição do PR, commits e fragmento do changelog estão em termos neutros e não descrevem o caminho antigo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests/test_mutante_diz_a_verdade.py` (16 testes, verdes) e sondas em repositórios descartáveis. A suíte e a mutação são as do CI. O `gitleaks` não está no ambiente: lacuna registrada; na leitura do diff não há segredo.

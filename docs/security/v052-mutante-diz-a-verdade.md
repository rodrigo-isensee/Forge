---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: a48734ea36701bcdc6b3b23b6a9fb745cf06aa34
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1024 (PR 1989, volta 2)

Aprovado, com uma recomendação a corrigir antes do merge. O A3 e o A4 estão fechados: as sondas deles voltaram a sair com 2, como na develop. Dentro das cópias, a conferência nova só recusa. Sobrou um caso de borda com `--base`, entre dois mutantes da mesma rodada (A5). Nele, a spec inteira já aceitava na develop, por isso não bloqueia: é o mesmo critério usado no A3 e no A4.

Gatilhos: controle do Forge (ferramenta de mutação e catraca), CI/CD (a mutação do diff usa `--base`).

- ci: a48734ea36701bcdc6b3b23b6a9fb745cf06aa34 verde

afrouxamento real: sim, residual e só com `--base`, pelo A5. No resto, o PR só aperta. Com o A5 corrigido, não.

## Achados
- A5 (recomendado) bin/forge-mutante:1728 · Com `--base`, a conferência de um mutante aceito roda antes dos mutantes seguintes. Se um teste dela deixa estado fora da cópia, o seguinte pode sair 0 onde a develop saía 2 (reproduzido). Rodar as conferências só depois de todos os mutantes terem o seu veredito.

## Sondas

## Detalhe dos achados
**A3 fechado, no a48734ea3.** A rodada com os testes do diff voltou a ser a da develop (`bin/forge-mutante:1705`, `bin/forge-mutante:1724`). Depois do aceite, os testes inteiros rodam à parte, cada rodada em cópia limpa (`bin/forge-mutante:1736`). Testes: `test_arquivo_deixado_pelo_teste_de_fora_nao_salva_o_par_que_morre_nos_do_diff` e `test_arquivo_deixado_pelo_teste_de_fora_nao_salva_o_controle_vermelho_dos_do_diff`.

**A4 fechado, no a48734ea3.** O equivalente volta a ser cortado como na develop e leva também os testes inteiros (`bin/forge-mutante:2011`); os dois conjuntos têm de confirmá-lo. Teste: `test_equivalente_que_so_os_testes_do_diff_desmentem_e_recusado`.

**A5, severidade baixa.** Evidência: `bin/forge-mutante:1728`. A cópia limpa isola o que o teste deixa dentro dela, não o que ele deixa fora. Já existia no código da volta anterior; o parecer dela não o apontou. Quem alcança: o autor de um PR, em geral por engano, com um teste que não limpa o que cria. O que ganha: a mutação do diff verde num mutante que a develop recusava. Não dá poder novo a quem age de propósito, que já controla os testes. Correção conferida em cópia descartável: com as conferências no fim, o caso volta a sair 2, as sondas do A3 e do A4 seguem em 2 e os legítimos seguem em 0. Pede teste e mutante próprios. Esforço P. Dono: o autor do PR.

## O que foi conferido
Delta lido: a774c4fdf..a48734ea3 em `bin/forge-mutante`, testes e specs; e a decisão do mutante contra a base 2f3d3289c.

| Caminho, com `--base` | Contra a develop |
|---|---|
| uma troca | igual |
| várias trocas ou equivalente, sem corte | igual |
| várias trocas ou equivalente, com corte, recusado ou sobrevivente | igual |
| várias trocas ou equivalente, com corte, aceito | só aperta |
| mutante que vem depois de uma conferência | igual, fora o A5 |

- Só recusa: a conferência só começa com o mutante aceito, e toda saída dela que não é vazia vale 2 (`bin/forge-mutante:1728` a `bin/forge-mutante:1758`).
- O controle guardado por conjunto de testes não passa de um mutante a outro de forma nova: a mesma lista de testes recebe sempre o mesmo corte.
- Simulação da decisão, base e head lado a lado, com testes que deixam estado dentro da cópia: 20.000 specs sorteadas, 39.933 mutantes, nenhum com código menor no head. A mesma simulação acha 395 no código da volta anterior, o que mostra que ela enxerga o defeito. Com estado também fora da cópia, 52 mutantes saem com código menor: é o A5.
- Sondas reais em repositórios descartáveis, na base, no código anterior e no head: nove specs do A3, do A4 e de casos legítimos, nenhuma com código menor que a develop; e três rodadas do A5.
- Specs e testes editados no delta: mudam a âncora do trecho ou trocam a guarda do código que saiu pela do código novo; nenhuma guarda que segue no código perdeu o mutante.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests/test_mutante_diz_a_verdade.py` (30 testes, verdes), a simulação e as sondas acima. A suíte e a mutação são as do CI. O `gitleaks` não foi usado: lacuna registrada; na leitura do diff não há segredo.

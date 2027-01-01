---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-furos-triados
commit: e9d64643b9a3802947316de9773641c26e090340
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, E900.1663 (PR 2081)

Duas rodadas neste arquivo: a primeira, reprovada no head 40761903d, e a revalidação no head e9d64643b, aprovada. Vale a revalidação, no fim do arquivo.

## Rodada 1 (head 40761903d, reprovado)
As variantes citadas no PR eram recusadas, e nada que a develop recusa passava a ser aceito. O requisito pede também que a mesma família não tenha outra forma que ainda passe, e em duas das três famílias tinha. As entradas exatas foram só no relatório da etapa, porque o repositório é público.

### Achados da rodada 1
- A1, bloqueante, `tests/catraca.py:2669` no head 40761903d: a leitura nova da linha do rótulo não cobria a família inteira que ela trata. Cinco formas da mesma marcação passavam, também na develop. Severidade baixa: o passo de regras decide pelos arquivos do diff e segue pedindo o rótulo do dono, então a declaração sozinha não libera nada.
- A2, bloqueante, `tests/catraca.py:1642` no head 40761903d: a lista de usos que criam processo não cobria a família inteira. Três nomes não contavam na dispensa do dia a dia, também na develop. Severidade baixa: a dispensa ainda exige o parecer de segurança publicado.

## Revalidação (head e9d64643b, aprovado)
Os dois bloqueantes estão fechados, e o conserto não trouxe defeito novo. Resta uma recomendação de severidade baixa, em formas raras que a develop também aceita.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: e9d64643b9a3802947316de9773641c26e090340 verde

Delta lido: `forge-check parecer delta`, de 40761903d a e9d64643b, três commits; no domínio, `tests/catraca.py` e os dois arquivos de teste.

## Achados
- A3 (recomendado) tests/catraca.py:2675 · não explorável: formas raras da marcação ainda passam na linha do rótulo, iguais na develop e no head anterior; a declaração não libera nada, porque o passo de regras pede o rótulo pelos arquivos do diff; as entradas estão no relatório da etapa

## Detalhe dos achados
- **A1 fechado.** As cinco formas da rodada 1 barram no head novo e passavam na develop e no head anterior. O conserto trata o link pela estrutura, com aninhamento até um limite fixo (`tests/catraca.py:2664`), e não por caso. Provas: `test_link_de_qualquer_forma_nao_esconde`, `test_imagem_e_referencia_em_mais_de_uma_linha_nao_escondem` e `test_a_linha_perto_de_um_link_aberto_conta`.
- **A2 fechado.** Os três nomes, e mais um da mesma família, contam como uso a mais, como atributo, item de `import` e texto entre colchetes (`tests/catraca.py:1642`). O teste `test_todo_nome_que_cria_processo_conta_tambem_o_interno` percorre os módulos, com os nomes internos. Nos módulos que os dois arquivos do dia a dia importam, não achei outro nome que crie processo fora da conta.
- **A3, severidade baixa, recomendado.** A família não está fechada por inteiro: o que passa do limite de aninhamento e algumas grafias raras do endereço, do título e da quebra de linha ainda passam. **Critério da rodada 1 e desta:** na primeira, a cobertura incompleta bloqueou pelo requisito do pedido; nesta, a forma que a develop também aceita e que não dá ganho a ninguém é recomendação, como a delegação da etapa pede. Quem poderia usá-la é só o autor do PR, e ele não ganha a liberação. Correção mínima: ler o alvo do link com um leitor de estado único, sem limite de aninhamento, em vez de somar expressões. Esforço M. Dono: autor do PR, em cartão.

## Respostas às perguntas da etapa
| Pergunta | Resposta |
|---|---|
| Cada achado está fechado? | Sim, A1 e A2. |
| A família inteira? | No A2, sim, no que procurei. No A1, as formas comuns sim; restam as raras do A3. |
| O conserto trouxe defeito novo? | Não achei. As 14 linhas legítimas que testei, com o qualificador do modelo ou com outra declaração, seguem aceitas. |
| O corpo enorme segue com tempo limitado? | Sim. Em 35 corpos de 65.536 caracteres, o pior levou 0,40 s. |

**afrouxamento real: não.** A leitura nova só se soma às que já existiam, e a lista de nomes só cresce. Em 60.000 corpos aleatórios, nenhum que a develop recusa passou a ser aceito. Sobre o head anterior, 33 passaram a ser recusados e 1 deixou de ser: nele, o qualificador do modelo vem dentro de colchetes, e a develop já o aceitava.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os 28 testes dos dois arquivos do diff (`OK`), sondas locais comparando a develop, o head anterior e o novo, e os checks do PR no head. Suíte e mutação só no CI.

Não verificado: a página gerada pelo GitHub. Não havia leitor de referência da marcação no ambiente, e a equivalência das formas vem da regra da marcação. A troca de letras por outras parecidas é outra família e fica fora deste PR.

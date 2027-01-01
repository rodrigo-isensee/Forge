---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-transcrito
commit: 0197360ca74046926c7ff6e5340c7424236e034f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, E900.1538 (PR 2062)

## Parecer
Aprovado, com três recomendações, todas de texto ou de falso positivo. As regras da pasta de configuração passam a valer na pasta apontada, a de sempre continua valendo e o código só acrescenta recusa.

## Achados
- A1 (recomendado) docs/hooks.md:57 · A frase diz que a forma pela variável vale também no texto de interpretador. Ali só o caminho literal é reconhecido (S1), como a linha 138 já declara para todo o hook. Separar as duas coisas na doc e no corpo do PR.
- A2 (recomendado) hooks/conformidade.py:2396 · O `cd` lê a variável do ambiente, não o valor novo dado na linha: a pasta temporária é recusada como se fosse a de configuração (S2). A doc e o PR dizem que vale o valor novo. Usar o valor novo no `cd` ou declarar o falso positivo.
- A3 (recomendado) docs/hooks.md:57 · O limite do `cd` traz a grafia exata que o hook não reconhece, e o corpo do PR a repete. Trocar por texto geral: depois de `cd` com a variável em forma composta, o caminho relativo não é reconhecido.

## Sondas
- S1 · programa de interpretador entre aspas duas que grava um arquivo protegido, com a pasta pela variável · espera: recusa, pela linha 57 da doc · obtido: rc=0; com o caminho literal, rc=2
- S2 · linha que dá à variável uma pasta temporária, entra nela por `cd` e grava `settings.json` · espera: livre, pela linha 57 da doc · obtido: rc=2, R-CONFORMIDADE

## O que foi conferido
- **Simplicidade:** 69 linhas a mais no hook, um comportamento só. A pasta é lida por uma função, e a tradução dos caminhos, por outra; cada ponto de uso só age com pasta apontada.
- **O que saiu:** o commit c6d22fe475da1697ed3344553d7a2119a2c252ec tira do filtro do git uma condição que este mesmo PR tinha posto, com os três mutantes dela. O filtro volta ao texto da base. O teste do git na pasta apontada passa sem ela.
- **Paridade:** 18 comandos na pasta de sempre e na apontada, pelo caminho literal, deram o mesmo resultado nos 18. Pela variável, só os dois de interpretador diferem (A1).
- **Custo:** a suíte está verde nas dez partes no Python 3.12, a 5/10 inclusa, e o teto não mudou no diff. O log do CI não foi lido: o número de passos no 3.12 não foi visto, e os valores do corpo do PR são do autor.
- **Falso positivo do `find -delete`:** aceitável. Exige partir de uma pasta que contém a de configuração, a doc o declara, e partir de uma pasta mais funda passa (conferido).
- **Doc e corpo do PR:** dizem o que cobre e o que não cobre, fora os pontos de A1 a A3. Os termos são neutros.

afrouxamento real: não. Os alvos novos somam-se aos de antes, nenhuma recusa saiu e nenhum papel ganhou permissão.

## O que não foi testado
- A comparação das sondas com o hook da base: a trava recusou o comando, e ele não foi refeito.
- A suíte completa e a mutação não rodaram aqui: valem os checks do CI neste head.

## Provas
- `tests.test_conformidade_transcrito`: 17 testes, OK, com HOME e pasta de configuração descartáveis.
- Mutação das duas specs do diff (16 e 14 mutantes): verde no CI.

- ci: 0197360ca74046926c7ff6e5340c7424236e034f verde

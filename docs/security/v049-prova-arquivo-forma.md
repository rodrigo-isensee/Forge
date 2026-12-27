---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: e67fa1efbeda030eaadf494a3270845b3f2639d2
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, prova de arquivo fora da forma reprova (PR 1829, E1.4080)

Reprovado, por um bloqueante criado nesta volta. Os dois pontos recomendados da rodada anterior fecharam no selo e na entrega, na forma relatada. O detalhe e as entradas literais foram no relatório a quem coordena, porque o repositório é público.

Gatilhos: controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`)

- ci: e67fa1efbeda030eaadf494a3270845b3f2639d2 verde

Esperam, fora desse verde, só a `bateria` (os pareceres) e a `catraca` (o rótulo do dono).

## Achados
- A1 (bloqueante) bin/forge-check:13488 · reproduzido: prova que a entrega conferia, e reprovava com o arquivo ausente, deixa de ser lida quando a linha não começa no formato esperado; o selo aceita sem aviso e a entrega cumpre. Correção: o selo recusar a linha com prova tipada fora do começo, com teste e mutante

## Sondas
- S1 · brief com uma prova válida e outra, de arquivo ausente, em linha fora do formato (entrada literal no relatório) · espera: o selo recusa ou a entrega reprova · obtido: selo rc=0, entrega rc=0 e gravada como conferida; no commit anterior, entrega rc=1

## Delta lido
De `6af5c0da6b4345f75fcef5aa83acf4740bf09970` ao commit revisado; no domínio, só `bin/forge-check`.

## Detalhe do achado
- **O delta afrouxa controle? Sim.** A entrega passou a pular a linha que o selo já ignorava (`bin/forge-check:13488` e `:9598`). Alinhar as duas pontas está certo, mas foi pelo lado mais frouxo: nenhuma das duas recusa nem avisa. Vale para todos os tipos de prova que a entrega lê, não só `arquivo`.
- **Caminho:** quem escreve o brief usa outra marcação na linha; o agente não entrega o arquivo; a entrega é gravada como cumprida. É erro honesto, não ataque externo.
- **Severidade:** baixa. Nos 16181 briefs gravados, nenhuma linha está nesse caso. Bloqueia por ser regressão provada numa guarda, e porque afrouxar regra é decisão do dono (`R-CONFORMIDADE`, `R-DECISAO`), e o corpo do PR declara que não afrouxa.
- **Correção mínima:** manter a leitura única e fazer o selo recusar, com a forma certa na mensagem, a linha que traz prova com tipo conhecido fora do começo; a menção sem tipo segue livre. A entrega reprova a mesma linha, para o brief já selado. Teste, mutante e corpo do PR acompanham. Esforço P. Dono: o autor da branch.

## Achados anteriores
| Ponto | Estado |
|---|---|
| Primeiro recomendado da E1.4066 | fechado no selo (`bin/forge-check:9619`) e na entrega, pela guarda em `bin/forge-check:9589` |
| Segundo recomendado da E1.4066 | fechado na forma relatada, no selo e na entrega (`bin/forge-check:9580`); restam variantes da mesma família, já presentes na base, descritas no relatório como recomendação |

As duas guardas novas não recusam nenhuma prova `arquivo` dos briefs gravados que a versão anterior aceitava.

## Provas
- `tests.test_prova_arquivo_forma`: 10 testes, `OK`, na cópia de revisão.
- Sonda: 31 linhas de prova passadas pelo selo completo e pela leitura da entrega, no commit revisado e no anterior; o caso da S1 também de ponta a ponta, num repositório descartável.
- Suíte e mutação das duas specs do PR: verdes no CI do commit revisado; não repetidas aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda e o teste do PR. Varredura de segredos não rodada à parte: o diff não traz configuração nem credencial.

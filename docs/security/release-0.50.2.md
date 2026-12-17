---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 294ba50eaa5db520dcbe060e3c27eddb73a1d19f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: release-0.50.2 (E2.4, leva contra a main)

Leva `origin/main..294ba50e` (PR 1575, branch `melhoria/marca-0.50.2`): os PRs 1563, 1564, 1566, 1567, 1568, 1569 e 1570, já na develop antes da ordem do dono de 17/12 11:50, mais o 1574 e a marca (versão, CHANGELOG, pesos). O diff tem 64 arquivos. Fora de `docs/` e `tests/`, são só `bin/forge-check`, `bin/forge-contador`, `.github/workflows/ci.yml`, os dois `plugin.json` e o `CHANGELOG.md`. Nada foi apagado. `tests/config.json`, `docs/regras/` e `hooks/` não mudaram.

Gatilhos: controle de portão (`bin/forge-check`: AQ-5, selo do brief com `--codigo-em`, escopo da entrega, cobrança das decisões do dono), CI e workflow (nome do check exigido), regras afrouxadas rotuladas (1563, 1566, 1568, 1570, 1574).

- ci: o run 50118478715 do head 294ba50e está vermelho na parte 2/10. A única falha é `tests/test_pesos_teto.py:31`: `test_forge_mutante` pesa 235.6 s, acima do teto de 225 s. O peso vem dos pesos regerados na marca (`tests/pesos-d4.json`, commit 294ba50e). Não é segurança: vai ao `tech-lead` (E2.1/E3.1). Este parecer não afirma CI verde. As outras 9 partes, `bateria (pareceres)`, `bateria (passos)`, `bateria (verificações longas)`, a mutação e a catraca passaram.

## O que li
- Os pareceres de segurança dos itens estão todos `aprovado`, e o código de cada um não mudou depois do `commit:` dele. Os commits que tocam `bin/` e `.github/` na faixa são só os dos próprios itens. O merge 3005a230 que chega a `bin/` não tem resolução à mão (`git show --cc` sem trecho). Os pareceres: `v049-ci-bateria-dispatch-sem-parecer` (cbb6ddd3), `v049-metrica-inicio-develop` (ad78116c), `v049-decisao-fala-com-caminho` (b936b80a), `v049-entrega-pedido-revisar-sha` (895f0bc6), `v049-g2-testes-catraca` (36d92248), `release-0.50.1` (78bf347d, PR 1570), `release-0.50.1-leva` (f87345ca, PR 1567) e `v049-codigo-em-selo-base` (74816cce).
- Rodei no head `tests.test_selo_repositorio`, `tests.test_catraca` e `tests.test_forge_contador`: 685 testes, OK. Eles cobrem os ataques A1 a A8 e B1 a B6 do 1574, os filtros da catraca e o `--inicio`.
- Segredos: varri as linhas acrescentadas pelas formas de token de forja, chave de nuvem, chave privada, token de chat e chave de API. Nenhuma ocorrência.
- `bin/forge-contador`: só leitura do git local (`ls-tree`, `log`, `tag --no-contains`), com refs vindas de quem roda o comando. Não é portão nem tem fronteira de confiança.

## Afrouxamento (rótulo `afrouxa-regra`, por item)
Rótulos lidos com `gh pr view`: têm `afrouxa-regra` exatamente o 1563, o 1566, o 1568, o 1570 e o 1574. O 1564, o 1567 e o 1569 não têm, e o PR 1575 também não.
- 1563 (`ci.yml:873`): afrouxamento real: não. É um aperto: fora de `pull_request`, o agregador deixa de sair com o nome exigido `bateria`. A rodada de PR continua igual, e o `arvore-testada.py` lê só a rodada de PR. O rótulo vem só porque `.github/` é protegido.
- 1564 (`bin/forge-contador --inicio`): afrouxamento real: não. É uma medida, sem portão e sem rótulo.
- 1566 (`bin/forge-check:9528`, `:9565`, `:10304`): afrouxamento real: não. A linha `DECISÃO DO DONO` continua cobrada no brief. Só a citação da fala, na forma exata do `pedido fala --gravar` (dígitos ASCII, sem `..`, dentro de `docs/pedidos/` pela `dentro_da_raiz`), deixa de dar o falso `registro citado ausente`. A fala não é lida e não era fonte de decisões. Antes, a citação reprovava o brief sem ler nada.
- 1567 (pareceres da 0.50.1): afrouxamento real: não. Só documentos.
- 1568 (`bin/forge-check:4247`): afrouxamento real: não. O registro de bug do QA sem conferida entra no escopo só se cada commit muda apenas `docs/qa/` e traz o parecer de QA da branch e do pedido. Esse parecer tem `commit:` igual a um Revisar-sha de brief selado de QA, fora da base e ancestral dele. A barreira do E50.6 se mantém. É a prova da regra E62.1 de hoje, sem a conferida.
- 1569 (testes da catraca): afrouxamento real: não. Só testes e fixtures.
- 1570 (`bin/forge-check:2536`, `:4127`): afrouxamento real: não. O AQ-5 aceita `commit: X` só quando X equivale a `commit: R`, o merge-base. Para isso, `R..X` tem de trazer só pareceres do próprio PR (A ou M, modo 100644, nome na forma, branch, pedido e tipo da pasta), e depois segue o `commit_vale(X, head)` de hoje. O PR não ganha nada que `commit: R` já não daria. O dono autorizou em 17/12 11:48.
- 1574 (`bin/forge-check:10786`, `:11589`, `:12011`): afrouxamento real: não. Confere os três critérios do dono. (1) O sha que existe só no repositório do código sela, mas só na linha canônica da cópia do parecer (`fullmatch` do molde), e tem de existir e ser ancestral do Base-sha ou de `refs/heads/<branch>` desse repositório. (2) O sha que não existe nos dois segue recusado, porque o que não existe não é ancestral de nada. (3) Nada aceita sha sem conferir que ele existe. O repositório do código tem de ser o `Repositório de código:` do pedido (`repositorio_conferido`); um pedido ilegível recusa, e sem código vale a regra da raiz. Além disso, aperta duas regras: recusa o clone do controle pelo origin e confere o cabeçalho contra o pedido.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:874 · não explorável: o comentário (874-877) e o CHANGELOG.md:14 dizem que o nome exato só sai de rodada de PR; vale só para head que contém a linha 873 (A1 do parecer do 1563, ainda sem correção). Diga o limite e cite o RB2 como fecho do AT1. Só texto, sem caminho de ataque.

## Sondas

## Detalhe dos achados
- **A1**: é o A1 do parecer do PR 1563, que entrou na develop sem a correção de texto. O texto exagera o controle e pode levar a ligar a mescla automática sem o leitor por rodada (RB2). Severidade baixa. Correção mínima: acrescentar ao comentário de `ci.yml:874-877` e à entrada do `CHANGELOG.md:14` a frase "vale para head que contém esta linha; o fecho do AT1 contra head de base antiga é o RB2". Esforço P. Dono: `devops-engineer` (o envio do `ci.yml` é do dono). Vai para cartão, sem segurar a versão.
- Fora do diff e anterior à leva: o AT2 (catraca verde de outro PR no mesmo sha, lida pelo `forge-fechar` sem olhar a rodada) já existe na main e segue no cartão AT2-CATRACA-OUTRA-BASE. A leva não o piora.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: git, gh (só leitura) e os testes citados. A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH. É uma lacuna, que os passos do CI cobrem (`bateria (passos)` verde no run 50118478715).

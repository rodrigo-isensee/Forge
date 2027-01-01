---
tipo: qa
contrato: 1
pedido: release-0.51.4
branch: melhoria/release-0.51.4
commit: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2027-01-01
---
# QA: release-0.51.4

Leva dos 83 PRs da 0.51.4 julgada em conjunto, `1d73657150a7acd00ebb8d63949c1ccd9116f353..6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94` (PR 2083). Cada PR tem parecer próprio; aqui se conferiu como eles se juntam e o que muda para quem atualiza. Parte do ensaio ficou como não verificada (ver Limites).

- ci: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94 verde

Lido no run 53178334904 deste head: as 10 partes da suíte, o teto de pulados, a instalação, as verificações longas e a mutação; a catraca no run 53178334977. Pendentes na leitura, só os que esperam parecer.

## Achados

- A1 (recomendado) bin/forge-contador:183 · (negocio) projeto sem plugin.json e com a tag só na main: sem marca na develop, o --quadro soma todo cartão de Pronto, inclusive de versão já fechada; na 0.51.3 o mesmo ensaio dizia sem contagem. A versão pode parecer pronta antes.
- A2 (recomendado) templates/projeto/CLAUDE.md:15 · (negocio) o modelo passa a contar cartões entregues, mas o CLAUDE.md de projeto já criado segue com itens integrados; a atualização não o muda e o corpo do PR 2083 não pede a troca à mão.
- A3 (recomendado) CHANGELOG.md:9 · quem arquivou provas e volta à 0.51.3 precisa rodar antes o --voltar; nem a entrada do arquivar-historico nem o forge voltar-versao avisam. O corpo do PR só pede usar depois que todas as sessões subirem.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 projeto novo neste head | CT-01 | pasta vazia, sem repositório git | passou; hooks de git no projeto novo: não verificado |
| CA-2 atualização da 0.51.3 | CT-02, CT-07 | projeto criado pela árvore real da 0.51.3 | parte do projeto passou; troca do plugin e ponto de retorno: só pelo CI |
| CA-3 volta à 0.51.3 | CT-03, CT-07 | atualização não mesclada | parte do projeto passou; forge voltar-versao: só pelo CI |
| CA-4 cópia, fechamento, arquivamento e recibo juntos | CT-04, CT-07 | leitores das provas arquivadas | passou pela leitura e pelo CI; ensaio local do arquivamento: não verificado |
| CA-5 o que falta a quem atualiza | CT-05 | projeto já criado | passou, com A1, A2 e A3 |
| CA-6 afrouxamento da versão | CT-06 | regras protegidas | há; tabela abaixo |

## Cenários e resultado real

Projeto e pasta pessoal descartáveis, com as árvores reais das duas versões (`git archive` de `v0.51.3` e do head), sem tocar a instalação em uso nem os pedidos de verdade.

- **CT-01, projeto novo:** `forge-init` do head, stack python, numa pasta sem git: 39 arquivos, `.forge/versao` 0.51.4, nenhum marcador de preenchimento sobrando, `ci.yml` lido como YAML com os jobs `mudanca`, `suite` e `ci`, e `pre-push.local` aceito pelo `bash -n`. Contra o projeto criado pela 0.51.3 mudam só `CLAUDE.md`, `.forge/versao`, `pre-push.local` e `ci.yml`.
- **CT-02, atualização:** sobre o projeto da 0.51.3, `forge-upgrade --simular` e `forge-upgrade` do head saem sem erro, criam `forge/upgrade-0.51.4` e mudam só `.forge/versao`.
- **CT-03, volta:** de volta à `develop`, árvore limpa e `.forge/versao` 0.51.3. O `forge-upgrade` da 0.51.3 sobre o projeto em 0.51.4 diz que não há o que fazer.
- **CT-04, como se juntam:** `--provas` move selo, entrega e parecer conferidos; o `forge-check`, `forge_voltas`, `forge-placar`, `forge_governanca`, o hook `agentes` e o trecho do `forge-fechar` que lê pareceres citados expandem as partes. O `forge_estado` não expande, mas a ferramenta só move prova com 3 dias ou mais. O recibo pede o `forge-contador --quadro`, cuja saída segue na forma que o hook monta.
- **CT-05, quem atualiza:** `forge-atualizar`, `forge-voltar-versao`, `forge_versoes.py`, `forge-init`, `forge-upgrade`, `forge-doutor` e `hooks/hooks.json` não mudam contra a main. Sem migração nova. Contador ensaiado no projeto novo e numa cópia com tag só na `main` (A1). `ci.yml` e `pre-push.local` de projeto já criado mudam à mão, como o corpo do PR diz.
- **CT-06, afrouxamento:** linha e tabela em "Regras afrouxadas na versão", sobre a lista do corpo do PR 2083.
- **CT-07, CI do head:** os testes do repositório de atualização, volta, cópia, fechamento, arquivamento e recibo fazem parte da suíte do run acima; não foram rodados localmente.

## Sondas

- S1 · forge-upgrade do head em projeto da 0.51.3 · espera: só a versão muda · obtido: 1 arquivo, .forge/versao
- S2 · forge-upgrade da 0.51.3 em projeto já na 0.51.4 · espera: nada muda · obtido: nada a fazer
- S3 · forge-contador --quadro em projeto novo sem origin · espera: 0 de 20 · obtido: 0 de 20
- S4 · tag só na main e 1 cartão fechado antes dela · espera: 0 ou sem contagem · obtido: 1 de 20 (A1)
- S5 · resumo das novidades de 0.51.3 para 0.51.4 · espera: lista sem erro · obtido: 97 linhas, nenhuma pede migração

## Regras afrouxadas na versão

afrouxamento real: sim. A versão leva os PRs abaixo, em que ao menos um dos três pareceres do próprio PR vê uma conferência aceitando o que antes recusava; a marca em si não afrouxa nada. O motivo de cada um é a decisão indicada. A tabela reproduz a lista do corpo do PR 2083; aqui só o #2021 foi conferido no diff.

| PR | O que passa a ser aceito | Decisão que cobre |
|---|---|---|
| #2009 | O endereço do repositório com e sem `.git` conta como o mesmo no registro de autoria | dono, 30/12 07:55 |
| #2011 | A catraca lê o texto do PR como a página o mostra | dono, 30/12 14:54 |
| #2013 | O leitor aceita a prova arquivada; encerrado pelo #2025 | dono, 29/12 18:00 e 30/12 14:53 |
| #2024 | O mesmo nos outros leitores; encerrado pelo #2025 | dono, 29/12 18:00 e 30/12 14:54 |
| #2015 | O envio só de parecer não repete a suíte que o mesmo conteúdo já passou | dono, 30/12 11:51 e 14:54 |
| #2021 | No modelo de CI dos projetos, a junção não repete a suíte já verde no PR com o mesmo conteúdo; sem rótulo no PR | pedido do dono de 30/12 11:51; a confirmação para o modelo dos projetos segue sem resposta |
| #2027 | Três recusas da ferramenta de mutação que não eram falha de teste deixam de reprovar | dono, 30/12 15:24, item 1 |
| #2028 | No Forge, o autor entrega sem esperar o CI; a conferência e a junção seguem exigindo o verde | dono, 30/12 15:24, item 2 |
| #2034 | A junção automática na develop existe e nasce desligada; só o dono a liga; sem rótulo no PR | dono, 30/12 15:24, item 4 |
| #2038 | O teste só renomeado, com o corpo igual, não conta como apagado | dono, 30/12 15:24, item 7c |
| #2040 | O teste do orçamento de 1 MB conta só o tempo de processador; sem rótulo no PR | dono, 30/12 15:24, item 13 |
| #2045 | A conferência prévia do nome do teste aceita alguns nomes que recusava | dono, 31/12 12:04 |
| #2049 | A limpeza tira a cópia cujo commit local está inteiro num commit do servidor; perdem-se mensagem, autor, data e nomes locais | dono, 30/12 15:24, item 5 |
| #2058 | O autor roda na máquina só o teste do próprio item; os outros ficam com o CI do PR | dono, 31/12 10:44; a exceção à R-QA nos títulos segue sem resposta |
| #2078 | A prova antiga pode sair do pedido, só pela ferramenta, para uma parte com a mesma guarda | dono, 29/12 18:00 |

O #2021 e a exceção do #2058 não são tratados aqui como decididos.

## Limites
- **Não verificado, hooks de git no projeto novo:** a configuração que os liga saiu do ensaio; o projeto novo foi criado sem repositório git.
- **Não verificado, `forge atualizar` e `forge voltar-versao` de ponta a ponta entre as duas versões:** os dois são da pessoa no terminal e também consultam aquela configuração; o `forge-doutor` não rodou. Vale o CI do head, e os programas são os mesmos da main.
- **Não verificado, ensaio local do `arquivar-historico`:** os hooks da sessão recusaram a ajuda do comando e a gravação do pedido de ensaio; não foi refeito por outro meio.
- Sem ensaio local de `forge-copia` nem de `forge-fechar`; sem `gh` contra repositório descartável.
- Sem suíte nem mutação locais, por pedido do brief. Nenhum teste novo, então não há vermelho antes do verde a colar.
- Carga do cgroup não lida (sem `cpu.pressure`); não houve medida de velocidade.

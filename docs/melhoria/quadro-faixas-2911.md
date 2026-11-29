# Quadro por arquivo: faixas de Pronto para fazer (29/11, ordem do dono, E14.334)

Contagem em Pronto para fazer: antes 83, depois 80 (3 fusões). O brief falava em 82 antes; o quadro lido no momento tinha 83 (a E14.333 deixou 2 cartões absorvidos soltos, ver fusões). Nada fechado nem movido de coluna. O `KANBAN.md` não foi para commit (o Jarvis salva o quadro).

Método: arquivos principais lidos do texto do cartão e conferidos na `develop` (31ddb4069): existência do arquivo, linhas citadas e, onde há branch retomada, `git diff --stat origin/develop...<branch>`. Cada cartão ganhou na Obs. `arquivos: ...`, `faixa: <arquivo> (fila k/n; defeito ou Métricas)` e, com dois arquivos de faixas diferentes, `outra faixa: ...`. Fila: defeitos (DEFEITO, SEGURANÇA) primeiro, depois Métricas, depois o resto na ordem do quadro. Cartão com dois arquivos vai à faixa do mais disputado (`bin/forge-check`, depois `bin/forge-fechar`, `hooks/conformidade.py`, `hooks/pesado.py`). As linhas do quadro foram reordenadas por faixa; nenhuma coluna mudou.

## Faixas (arquivo, cartões, IDs em ordem de fila)

- `bin/forge-check`: 30 cartão(ões): ENTREGA-PARECER-FORA-DA-CLASSE, TAMANHO-NUMSTAT-BINARIO, BRIEF-SONDA-ESCRITA-FALSA, SEG-GIT-FORA-DO-SANDBOX, O2-ABRIR-PR-UNICO, PR-DESCRICAO-PELO-MODELO, MERGE-SEM-ENTREGA-CONFERIDA, M2-MOVER-VARIOS, M2-CAIXA-DECISOES, G3-PARTE2-DOCSTRING, ENTREGA-POR-BRANCH-RESTO, ROTULO-PELO-TIME-FERRAMENTA, O3-CORTE-300-NO-BRIEF, O4-PROXIMO-SO-DO-DONO, VOLTAS-REVISOR-WT-RUIDO, ENTREGA-RECONHECE-PARECER-DE-RELEASE, F5-TAMANHO-PELA-FERRAMENTA, BRIEF-SEM-PR-PROVA-PENDENTE, RASCUNHO-POR-AGENTE, GERADOR-BRIEF-SOBRE-BRANCH, FORGE-CHECK-TMP-FORA-DO-CLONE, GERADOR-UNICO-JUNTAR-REGERAR, MOVIMENTO-ID-REPETIDO, PREVIO-ACEITA-CI-DO-REVISADO, ENTREGA-ISENTA-CATRACA-CONFERENCIA, BRIEF-PEDIDO-UMA-FONTE, BRIEF-D2-CORPO-E-CAMINHO-LITERAL, C5A-PENDENCIAS-DO-STATUS, FORGE-CHECK-GIT-EM-LOTE, BRIEF-BASE-ATUAL-CONFERIDO
- `bin/forge-fechar`: 6 cartão(ões): FECHAR-MERGE-COMMIT-NA-DEVELOP, MERGE-SO-MERGE-COMMIT-NA-DEVELOP, FECHAR-RELE-PR-NO-ERRO, PR-MAIN-CITA-ROTULOS, FECHAR-LINKS-DOS-AUXILIARES, LIMPEZA-MP6-NAO-DEU-CONTA
- `hooks/conformidade.py`: 6 cartão(ões): HOOK-PROPRIA-COPIA, ROTULO-PELO-TIME-BARRADO, C1B2-PROTOCOLO-VAZIO, HOOK-LEITURA-COM-VARIAVEL, CUSTO-HOOK-REDUZIR, HOOKSPATH-SO-LEITURA
- `hooks/pesado.py`: 5 cartão(ões): GIT-FORA-DO-PONTO-UNICO, REMOVER-TRAVA-PESADO, O7-VIGIA-PRAZO, O7-SEMAFORO-PESADO, ENVIOS-PESADOS-LIMITE-SIMULTANEO
- `bin/forge-testes`: 4 cartão(ões): AFETADOS-LOCAIS, VERMELHO-POR-CLASSE, VERMELHO-ERRO-NA-BASE, FORGE-TESTES-MAPA-WORKFLOWS
- `agents/jarvis.md`: 3 cartão(ões): JARVIS-DESCRICAO-E-ROTULO, JARVIS-CONFERE-CHECKS-15MIN, SEGURANCA-RECOMENDADO-NAO-EXPLORAVEL
- `tests/catraca.py`: 3 cartão(ões): CATRACA-ROTULO-SO-AFROUXA, CATRACA-PROMOCAO-API-FALHA-ESPERA, VERSAO-E-CHANGELOG-SEM-REVIEW
- `docs/qa/fixtures-libera-velhas.md`: 2 cartão(ões): TRAVA-MODELO-FIXTURES, MP1311-FALSOS-POSITIVOS
- `skills/qa-testing/SKILL.md`: 2 cartão(ões): RESGATE-MUTANTES-E-SKILLS-BRANCHES-VELHAS, BP12-DADO-REAL-CEDO
- `.github/workflows/ci.yml`: 2 cartão(ões): VALIDAR-YAML-DO-WORKFLOW, ESPERA-AMARELA-RECOMENDADOS
- `templates/projeto/`: 2 cartão(ões): BP15-ENTREGA-DE-PRODUTO, BP9-IDENTIDADE-AGENTES
- `tests/test_pre_push_trava.py`: 1 cartão(ões): TESTE-IDIOMA-PREPUSH
- `scripts/preparar-estacao.sh`: 1 cartão(ões): GIT-SEM-LAZY-FETCH-ANTIGO
- `docs/hooks.md`: 1 cartão(ões): DOC-HOOKS-PAPEL-SESSAO
- `docs/regras/README.md`: 1 cartão(ões): O7-README-REGRAS
- `scripts/jarvis-forge`: 1 cartão(ões): O5-SESSAO-COPIA-DEVELOP
- `bin/forge-vigiar-ci`: 1 cartão(ões): O6-VIGIA-CI-POR-PR
- `(arquivo a definir)`: 1 cartão(ões): M2-REFILA-POR-TEMPO
- `bin/forge-ritmo`: 1 cartão(ões): M2-REGISTRO-RITMO-DIA
- `hooks/agentes.py`: 1 cartão(ões): M2-PAPEL-APOS-REINICIO
- `templates/projeto/.githooks/pre-push`: 1 cartão(ões): PREPUSH-MODELO-FALHA-ABERTA
- `docs/protecao-de-branch.md`: 1 cartão(ões): RULESET-DEVELOP-APAGAR-REESCREVER
- `skills/kanban-metricas/SKILL.md`: 1 cartão(ões): MEDIDA-TETOS-RETRO
- `hooks/hooks.json`: 1 cartão(ões): BP10-HIGIENE-SEGREDO
- `.claude/CLAUDE.md`: 1 cartão(ões): CLAUDE-MD-VERSAO-ATE-9
- `docs/regras/R-DECISAO.md`: 1 cartão(ões): PR-DE-REGRA-NA-HORA-DA-DECISAO

## Fila mais longa

`bin/forge-check`: 30 cartões (38% do quadro), um agente por vez. Os 7 primeiros são defeitos; os 2 de Métricas (M2-MOVER-VARIOS, M2-CAIXA-DECISOES) vêm logo depois. Em seguida `bin/forge-fechar` e `hooks/conformidade.py` (6 cada) e `hooks/pesado.py` (5).

## Fusões (sobrevive o ID mais antigo; a Obs. do sobrevivente tem JUNTA <ID>)

1. BRIEF-SONDA-ESCRITA-FALSA absorve BRIEF-ACHADO-ESCRITA-FALSA: mesmo defeito do brief selar; a E14.333 deixou o texto da junção na Obs. de O7-VIGIA-PRAZO e o cartão absorvido solto; a junção foi ao cartão certo.
2. PREPUSH-MODELO-FALHA-ABERTA absorve PREPUSH-FALHA-FECHADA: mesmo defeito do pre-push do modelo; a E14.333 deixou o texto da junção na Obs. de GERADOR-BRIEF-SOBRE-BRANCH e o cartão absorvido solto; a junção foi ao cartão certo.
3. F5-TAMANHO-PELA-FERRAMENTA absorve F5-TAMANHO-NO-ABRIR-PR: é onde o F5 (recusa na abertura do PR) mora, por ordem do dono de 29/11.

As duas primeiras completam a E14.333; a terceira é nova.

## Dúvidas da E14.333 revistas (não juntei; ficam como cartões separados)

- REMOVER-TRAVA-PESADO, ENVIOS-PESADOS-LIMITE-SIMULTANEO, O7-SEMAFORO-PESADO: remover a trava e pôr um semáforo são mudanças diferentes, e ENVIOS traz conflito a decidir pelo dono. Ficam na mesma faixa `hooks/pesado.py`, em fila.
- ROTULO-PELO-TIME-BARRADO (diagnóstico do que barra), ROTULO-PELO-TIME-FERRAMENTA (hook ou forge-fechar), JARVIS-DESCRICAO-E-ROTULO (regra do Jarvis): partes diferentes, faixas diferentes.
- O2-ABRIR-PR-UNICO (comando único com mutantes e catraca) e O3-CORTE-300-NO-BRIEF (corte no brief, não na abertura) seguem separados do F5, na mesma faixa.
- GIT-FORA-DO-PONTO-UNICO (hooks/agentes.py e hooks/pesado.py) e SEG-GIT-FORA-DO-SANDBOX (jarvis-forge, hooks, forge-fechar): escopos e faixas diferentes.
- ENTREGA-PARECER-FORA-DA-CLASSE e ENTREGA-RECONHECE-PARECER-DE-RELEASE: causas diferentes no mesmo arquivo; ficam em fila em `bin/forge-check`.
- HOOK-LEITURA-COM-VARIAVEL e MP1311-FALSOS-POSITIVOS: o segundo diz que não ganha volta; ficam separados.
- Nova dúvida: FECHAR-MERGE-COMMIT-NA-DEVELOP (conserto da linha 223, defeito, mesmo agente do #1008) e MERGE-SO-MERGE-COMMIT-NA-DEVELOP (guarda geral mais comando do Jarvis com --merge): a primeira parte coincide, mas o segundo cartão tem escopo maior. Ficam em fila adjacente em `bin/forge-fechar`; o tech-lead pode juntar no brief.
- Propostas de limpeza de 28/11 que esperam o dono (JUNTAR em JARVIS-DESCRICAO-E-ROTULO, VERMELHO-POR-CLASSE, CATRACA-ROTULO-SO-AFROUXA): não toquei; a faixa já deixa os pares lado a lado.

## Limites do que foi conferido

- M2-REFILA-POR-TEMPO: o cartão não diz onde fica a fila; arquivo `não medido`, faixa `(arquivo a definir)`.
- BP9, BP12 e BP15 têm escopo aberto; os arquivos são estimados pelo texto (templates e skills), não por diff.
- ROTULO-PELO-TIME-BARRADO é investigação; `hooks/conformidade.py` é estimado.
- Números de linha dos cartões (ex. `bin/forge-fechar:223`) vieram do texto deles; a `develop` atual já mudou algumas.

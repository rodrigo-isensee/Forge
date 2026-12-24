---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ferramentas-git-neutro
commit: 0ac491db9e78d9b23f4d99779743ec1927a6453e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3933), ferramentas de teste pelo caminho protegido do git (PR 1737)

Escopo lido: o diff de f0b87856 a 0ac491db (cinco arquivos de `bin/`, o teste novo, os testes e as specs de mutante tocados, o fragmento), o `git()` de `bin/forge-check`, de onde vem a proteção, e o corpo do PR. O parecer vale só para as leituras deste diff.

Gatilhos: controles do Forge (ferramentas de teste e de mutação que o portão usa)

**afrouxamento real: não.** Nenhuma recusa, conferência ou limite saiu, e sem o `forge-check` ao lado as ferramentas param com erro em vez de ler sem proteção. O que fica mais estreito está declarado no PR: mudança não commitada dentro de um submódulo vira aviso, e a troca de commit dele continua contando.

- ci: 0ac491db9e78d9b23f4d99779743ec1927a6453e verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado neste diff.

**As leituras deste diff passam pelo caminho protegido?** Sim. No `forge-testes` e no `forge-mutante`, o `git()` de cada um, a leitura de arquivo no commit, a busca de texto, o resumo do `--regerar` e o `resolver` saem por `git_lido` (`bin/forge_apoio_testes.py:180`). O `forge_erros` usa a mesma função do `forge-check` (`bin/forge_erros.py:213`). A lista de proteção não foi copiada.

**Falha fechada:** `forge-check` ausente, link no lugar dele, git que não roda ou que passa do limite viram erro (`bin/forge_apoio_testes.py`, `_forge_check` e `git_lido`; teste `Falhas`). A configuração é relida a cada chamada, então mudança no meio da rodada não escapa (teste `test_programa_definido_depois_da_primeira_leitura`).

**Busca da base:** passa pela mesma função, com os ganchos desligados e sem abrir submódulo (testes `BuscaDaBase`). O nome do ramo segue validado antes e vai depois do fim das opções. Das variáveis do git herdadas, só as de configuração chegam a ela.

**Mensagem de erro:** traz o comando e o código de saída, sem o texto do git, que podia citar endereço do remoto.

**Conferido aqui:** os 20 testes de `tests/test_ferramentas_git_neutro.py` passam; os casos com programa plantado provam antes, com o git comum, que ele dispara. Em repositório descartável, com programa que só cria um arquivo-marca, as leituras de conteúdo deste diff não rodaram diff externo, conversor de texto nem filtro da cópia, e devolveram o resultado certo. Variável herdada que aponta outro repositório não desvia a leitura.

**Mutantes:** as specs antigas editadas mantêm a guarda e acompanham o lugar novo dela; as isenções retiradas não são mais necessárias. A mutação do diff está verde no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura, testes do diff e sondas locais em repositório descartável, com git 2.53. A suíte inteira e a mutação ficam no CI.

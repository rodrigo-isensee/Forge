---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: 793280d18e8dd708096497a95f42462217bede7a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, leitura do git no controle, no decisor e no reuso da suíte (E1.3860)

## Achados
- A1 (bloqueante) bin/forge_decisor.py:59 · o `append` importa o primeiro `forge_controle` do `sys.path`, não o vizinho que a docstring promete; no executor do `forge-mutante` vem o de outra cópia, e a guarda "sem o git, a confirmação não vale" fica sem prova: o mutante sobrevive e o CI sai vermelho
- A2 (recomendado) bin/forge_controle.py:67 · submódulo cuja pasta foi apagada conta como não conferido: a base salvava a remoção, agora sai `nao-verificavel`, embora não haja conteúdo escondido; a docstring só fala em pasta não vazia. Trate a pasta ausente como vazia ou documente o caso

## Sondas
- S1 · outra pasta `bin` antes no `sys.path`, `forge_decisor` carregado pelo caminho, `parecer_no_git(raiz, "README.md")` · espera: `forge_controle` do vizinho · obtido: ImportError de `git_neutro`, com o `forge_controle` da outra pasta
- S2 · CI, `forge-mutante tests/mutantes/v0480-d5-filtro-decisao.json` · espera: todos morrem · obtido: sobreviveu o de `bin/forge_controle.py:57`, saída 1

## Parecer
Reprovado por um bloqueante, de conserto pequeno. O resto do desenho está certo.

**A1.** `sys.path.append` põe a pasta no fim da busca, então qualquer `forge_controle` anterior vence, e cada chamada acrescenta mais uma entrada. Pelo `bin/forge-check` o resultado é o certo; o problema é o módulo depender de quem o chama. Sugestão: carregar pelo caminho do arquivo, como o `controle()` de `scripts/suite-paralela.py` já faz, ou `insert(0)` com a retirada no `finally`, como em `bin/forge_governanca.py`. Junto, um teste com outra pasta antes no `sys.path`. O mutante não precisa mudar.

**O módulo comum serve aos três sem mudar o resultado?** Na cópia comum, sim, quando o módulo carregado é o certo (A1). Comparei a base e o head em 13 repositórios de brinquedo (hash da suíte, parecer do decisor, lista de mudados e `salvar`): limpo, mudado, novo, apagado, nome com acento, no índice, modo trocado, mudança fora da lista, quadro desfeito, `autocrlf` e três de submódulo. As diferenças:
- quadro mudado só no índice: era `erro`, agora é `nada`, como o PR declara;
- submódulo de pasta cheia em `docs/`: era `nada`, agora é `nao-verificavel`, e a suíte não reusa, como o PR declara;
- submódulo de pasta apagada em `docs/`: era `salvo`, agora é `nao-verificavel`, o que o PR não declara (A2).

**Commit do salvamento:** segue no git comum, com as recusas de antes (`R-VERIFY`). O `--allow-empty` só alcança a mudança desfeita entre a conferência e o commit.

afrouxamento real: não. As leituras falham fechadas, os casos novos recusam mais do que antes e nenhum teste perdeu verificação. As duas isenções de mutante são de guarda que mudou de lugar, e o mutante dela, no `bin/forge-check`, morre no CI.

**Provas**
- `bin/forge-mutante --cobertura --base origin/develop`: rc=0; toda guarda mudada está coberta ou isenta com motivo.
- `tests.test_controle_git_neutro`, `tests.test_forge_controle`, `tests.test_decisor` e `tests.test_suite_reuso`: 108 testes, OK.
- CI do head: vermelho na mutação de `tests/mutantes/v0480-d5-filtro-decisao.json`; as outras specs do diff passaram.

---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-agentes-git-ponto-unico
commit: b4af760c61124d9939ffb9a4c78a3a52f5df1e7f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.472, PR 1025, 1ª rodada)

Escopo: GIT-FORA-DO-PONTO-UNICO na parte de `hooks/agentes.py` (E14.446). Diff `1e2ac345..b4af760c`: `hooks/agentes.py` (5 linhas de código), `tests/test_hook_agentes_git.py` (novo), `tests/mutantes/v048-agentes-git-ponto-unico.json` e o fragmento do changelog.

- ci: b4af760c61124d9939ffb9a4c78a3a52f5df1e7f verde

## Achados
- A1 (recomendado) hooks/agentes.py:1125 · o filtro das GIT_* herdadas repete o de `git()` do forge-check; uma função do forge-check que devolva o ambiente do ponto único (GIT_* fora e GIT_SEM_TRANSPORTE) evitaria que a próxima mudança da receita esqueça o Popen do lote.

## Parecer
Aprovado.

- Faz o que a etapa pede, nem mais: o Popen do `cat-file --batch-check` passa a usar `fc.GIT_NEUTRO` e `fc.GIT_SEM_TRANSPORTE`, as constantes do ponto único, em vez de uma cópia da receita. A ordem do merge do dicionário está certa (as GIT_* herdadas saem antes, a receita entra depois). O lote continua com uma pergunta por linha (`write`, `flush`, `readline`), sem mudar o protocolo de E50.1.
- A diferença para `git()` é justificada no PR: o `run` entrega a entrada inteira de uma vez, e `cat-file` está em `GIT_SEM_FILTRO`, então nem a leitura de filtros nem `GIT_VALORES` se aplicam. Sobra o filtro do ambiente repetido (A1, recomendado).
- Nenhum outro git do hook fica fora do ponto único: em `hooks/agentes.py`, o único `subprocess` é esse Popen (busquei `subprocess.`, `os.system`, `os.popen`, `check_output`); o resto passa por `self.fc.git`.
- Teste de comportamento real: clone parcial com `remote.origin.uploadpack` apontando para um programa que deixa marca. O objeto ausente sai `None` e a marca não aparece; o objeto presente segue respondido. O ambiente do subprocesso de teste é limpo (GIT_* fora, HOME temporário, `sem_manutencao`). Rodei os dois testes (OK), e o mutante declarado em `tests/mutantes/v048-agentes-git-ponto-unico.json` (tira o `GIT_SEM_TRANSPORTE` de hooks/agentes.py:1125) morreu com git 2.43. Nessa versão não há `GIT_NO_LAZY_FETCH`, então o `GIT_ALLOW_PROTOCOL=none` sozinho fecha o caminho. `forge-mutante --cobertura --base 1e2ac345` não apontou falta.
- Tamanho (H1): 5 linhas de código, um comportamento.
- Leitura (`praticas.md`): nomes e comentário claros, com a referência do cartão; regras com ID respeitadas. A segurança aprovou em parecer próprio (`R-SEGURANCA`), e eu só cito.
- Não refiz o que é do QA: o ramo `GIT_NEUTRO` sem mutante e a `catraca (conferência)` vermelha no corpo do PR estão no parecer do QA. O `catraca` do head espera os pareceres e o rótulo.

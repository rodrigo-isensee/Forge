---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-teste-maquina-privada
commit: 4931f06df2de3bb00e0819fcce9c69ed1074803a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (ambiente do forge-mutante por lista positiva, PR 1435)

Etapa E1.1860, brief v049-tech-lead-1002, head 4931f06d. Primeira rodada. Autor E1.1792 (PR B1 de `docs/arquitetura/mutante-carga-e-vez.md`).

- ci: 4931f06df2de3bb00e0819fcce9c69ed1074803a verde

CI (run 49153071478 e catraca 49153071517): as 10 partes da suíte, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (passos)`, `teto de pulados`, instalação e catraca/conferência estão verdes no head, e `bateria (suíte verde, falta parecer)` espera os pareceres. Pela decisão do dono de 13/12, a prova é o CI, sem linha de suíte local.

Contagem: 0 bloqueantes, 2 recomendados.

## Achados
- A1 (recomendado) tests/test_forge_mutante.py:427 · os 3 pontos tocados (427, 829, 1053) chamam o forge-mutante sem `-I`, ao contrário do 873 e dos demais; a lista positiva já tira PYTHON*, mas `-I` fecha o site do usuário e iguala os 4 pontos.
- A2 (recomendado) tests/test_forge_mutante.py:39 · `ambiente_isolado` repete as 6 chaves GIT_* do `AMBIENTE` (linha 26); uma constante comum evita que as duas listas se afastem.

## Parecer
Aprovado. O diff próprio contra a `develop` (7efe63e5; o 4931f06d é só o merge da base) toca `tests/test_forge_mutante.py` e o fragmento `changelog.d/v049-mutante-teste-maquina-privada.md`, nenhuma linha de produção, como pede a E1.1792. O resto do `git diff 506a8c88...4931f06d` vem do merge da `develop`.

- Antes de começar: `gh pr view 1435 --json headRefOid` deu 4931f06d, o Revisar-sha, sem commit depois dele.
- Escopo: os 4 pontos que rodam o script (`Execucao.rodar`, o Popen de `--processos 3`, o teste de sinais com `FORGE_ENTRADA=push` e `Cobertura.rodar`) passam por `ambiente_isolado`. Ele monta o ambiente por lista positiva (PATH, LANG, HOME e TMPDIR privados, `FORGE_MAQUINA` em `<base>/maquina`, GIT_*), sem `FORGE_*`, `PYTHON*` nem `CLAUDE_*` de quem roda o teste (S7, S8, X12). Em `Execucao`, a base fica fora do `repo/`, e em `Cobertura` a pasta temporária é separada, então o `git status` do repositório de brinquedo continua limpo. A classe AR-4 é a que este PR conserta: nada a registrar.
- Oráculo: rodei `Execucao`, `MutacaoDirigida` e `Cobertura` no sandbox, 135 testes OK, rc=0, em 116 s (o pedido registra 50 de 61 antes).
- Teste novo: `test_ambiente_do_filho_nao_herda_o_de_quem_roda_o_teste` confere o comportamento do filho (rc 0, a pasta `maquina` privada criada, o stderr sem semáforo e sem "sem a vez"), não só o texto. Sonda: com a linha 428 voltada ao `{**AMBIENTE, ...}` antigo, o teste falha (FAILED, failures=1). Restaurei a árvore depois.
- Mutação: o diff não tem guarda nova nem mudada (só teste), então não há spec a declarar.
- Regras de leitura do `praticas.md` que alcançam o diff: só A1 e A2, ambos recomendados. A mensagem do commit segue o Conventional Commits e o fragmento fica em `changelog.d/`.

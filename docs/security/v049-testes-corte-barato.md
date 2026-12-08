---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-corte-barato
commit: 4951794e77e62cb895eb734df1bbe8df02c7bd62
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 E1.993 (1ª rodada do PR 1325, cartão FORGE-TESTES-AFETADOS-DEIXA-DE-FORA-TESTE-BARATO, E1.983)

Diff lido: `git diff 02765407...4951794e` (`bin/forge-testes`, `tests/test_forge_testes_corte_barato.py`, `tests/test_afetados_catraca_custo.py`, spec de mutante, fragmento do changelog).

## Gatilhos
Gatilhos: arquivo de controle (`bin/forge-testes`, plano local dos testes afetados).

## Achados
- A1 (recomendado) bin/forge-testes:766 · não explorável: só tira teste do plano local; o CI roda a suíte inteira. O gatilho lê só bin/, hooks/ e scripts/: diff só em tests/ que roda git (a classe do #1132, tests/test_vigiar_ci.py) fica sem o test_ambiente_git; o #1132 casou só pelo bin/forge-vigiar-ci

## Sondas

## Detalhe dos achados
- **Sem afrouxamento** (`bin/forge-testes:788`). A mudança só acrescenta módulo ao plano reduzido, depois do núcleo e da regra do MAPA; `LIMITE_LOCAL`, a catraca e o caminho da suíte completa não mudam. `roda_git` (`:766`) só devolve booleano: lê o arquivo do diff dentro das pastas da catraca, sem shell nem execução; caminho apagado, binário ou ilegível dá `False` (falha só reduz o plano local, que já não é portão). A regex (`:731`) não tem retrocesso catastrófico. 9 testes do módulo novo OK localmente (0,17 s); o `PeloComando` roda o git do brinquedo com `sem_manutencao` e `-I`.
- **Custo** (`:730`): o gatilho casa 71 dos 108 arquivos de bin/, hooks/ e scripts/, então quase todo diff de ferramenta leva os ~55 s; num plano que já passou de 1.000 testes, o acréscimo é marginal e troca um envio a mais ao CI (o caso do #1132) por menos de um minuto local. Vale; do lado da segurança é neutro.
- **A1, cobertura do #1132.** A guarda que pegou o #1132 (`tests/test_ambiente_git.py:228`, `LeituraEstatica`) lê os `tests/test_*.py`; a classe do defeito é módulo de teste que roda git sem o ponto único. Sonda local (brinquedo, `corte_local(["tests/test_novo.py"], (), raiz)` com `subprocess.run(["git", "init"])` no módulo): plano `['test_novo']`, sem o `test_ambiente_git`. O #1132 é coberto só porque `bin/forge-vigiar-ci` (que casa a regex) estava no mesmo diff. Fora disso, `/usr/bin/git push` em script não casa (`/` antes do nome). Correção mínima: `roda_git` aceitar também `tests/*.py` (mesma regex) e, se quiser, o caminho absoluto do git; um caso no teste novo. Severidade: informativa. Esforço: P. Dono: tech-lead (autor da E1.983). Marcado `não explorável:` porque não há atacante nem ganho: o CI roda a suíte inteira e barra o merge.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sonda local em repositório de brinquedo (biblioteca padrão), o teste novo do delta, check-runs do head (todos verdes, instalação de ponta a ponta inclusa; pendente só a espera do parecer). Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).

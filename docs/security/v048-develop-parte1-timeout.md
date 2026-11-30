---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-develop-parte1-timeout
commit: 79fb653bee3a8ced23dd23680ffe4debc5af4b7a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.787, PR 1065, timeout da parte 1/5 do CI de push da develop)

Gatilhos: controle do Forge (a divisão da suíte em partes do CI e o mapa do `forge-testes` usado pelo pre-push).

Lido, num clone próprio em `~/.forge-contrib/wt/v048-parte1-security-engineer`: `git diff 0db2ec58..79fb653b` (`tests/test_testes_tocados.py` +5, `tests/pesos-d4.json` regerado, fragmento do changelog) e `git diff 79fb653b..46962bf7` (só `docs/reviews/v048-develop-parte1-timeout.md`). Fora do diff: `textos_dos_testes`, `importados`, `fecho_de_importacao`, `modulos_do_teste`, `planejar` e `planejar_afetados` em `bin/forge-testes`, e a leitura das chaves de classe em `scripts/suite-partes.py`.

- Cache (`tests/test_testes_tocados.py:896-899`): o `lru_cache` vale só para a cópia do módulo que o `carregar()` da `MapaCobreImportacaoEVarredura` cria (`exec_module` novo; a `Oraculos`, que escreve em árvore temporária, usa outra cópia sem cache). As duas funções só leem a árvore, a classe chama o plano só com `RAIZ` e não escreve nela, e nenhum chamador muda o dicionário ou o conjunto devolvidos (a única escrita em `textos` é a do próprio construtor, `bin/forge-testes:556`). A ferramenta de produção não muda; o que o teste prova é o mesmo. Rodado aqui: a classe e `tests.test_pesos_teto`, `Ran 5 tests in 85.388s OK`.
- Pesos (`tests/pesos-d4.json`): 310 chaves antes, 366 depois, nenhuma removida; conferi que as 366 casam com módulo, classe e teste existentes e que todo valor é número finito em [0, 900). Chave nova só separa unidade; a completude da divisão (`scripts/suite-partes.py`) reprova unidade faltando ou repetida, e o CI do 79fb653b rodou as 5 partes verdes (a mais longa 9m25s, a 1/5 em 6m55s).
- Controles: `.github/workflows/ci.yml`, `tests/test_pesos_teto.py`, a catraca e os hooks sem diff; o teto de 15 min e a exigência de review, QA e segurança (E14.727) intactos. Sem segredo, comando externo, entrada nova nem dependência no diff (lido à mão).

## Parecer
Aprovado.

- ci: 79fb653bee3a8ced23dd23680ffe4debc5af4b7a verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. `gitleaks`, `zizmor`, `actionlint` e `osv-scanner` não estão no PATH desta estação (lacuna registrada); o diff não toca workflow nem dependência. Suíte inteira: no CI do PR 1065 (run 46502256789, no 79fb653b; o head 46962bf7 só acrescenta o parecer de review e está verde, run 46505584641).

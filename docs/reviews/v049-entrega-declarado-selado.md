---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-declarado-selado
commit: 19851bdadf6ac3fa34e62a28f8246e2fe0e54d6a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1750, PR 1430, PR-1 do ENTREGA-SEM-DECLARADO-VIRA-CONFIRA, X1 e X5)

Instância diferente do autor (entrega E1.1742). Review em paralelo com QA e segurança no mesmo head. `gh pr view 1430 --json headRefOid` = `19851bda`, sem commit depois dele.

## Escopo lido
- Diff `8dfdee79..19851bda`: `bin/forge-check` (+45 -9; `cmd_entrega`, `declarado_da_forma_antiga` nova, `declarado_da_entrega` extraída de `cmd_entrega_conferir`, docstring do topo), `bin/forge-testes` (o módulo novo no `FORGE_CHECK`), `tests/test_entrega_declarado_selado.py` (11 testes), `tests/test_selo_e_entrega.py` (a volta do `JanelaDaEntrega` passa para `docs/notas/`, no declarado do fixture; as asserções da janela não mudam), `tests/mutantes/v049-entrega-declarado-1.json` (ED1 a ED7), fragmento. Dentro do teto H1.
- Contra o arquivo de ameaças `docs/security/ameacas/entrega-sem-declarado.md`, PR-1: (a) gatilho `etapa == "codigo"` e `declarado_da_entrega` comum às duas formas: ok; (c) `ler_pedido_do_selo`: ok; (d) a forma `--pedido` com a mesma saída: ok (o bloco movido é o mesmo, a ordem das linhas `brief:` anteriores se mantém). (b) X5: só o brief achado é conferido; os anteriores unidos por `escopo_das_voltas` não (A1).

## Checklist
1. Pedido: X1 fechado (arquivo fora reprova sem `--brief`); X5 só pela metade (A1). Sem `--brief`, sem brief selado e etapas de portão ficam como hoje, com teste.
2. Regras: `bin/forge-check` protegido, classe C; não afrouxa (o `confira` rc 0 vira rc 1 para o fora); fragmento em `changelog.d/`, `CHANGELOG.md` intocado; `R-NEUTRO` ok. A lista de arquivos do PR omite `bin/forge-testes` e `tests/test_selo_e_entrega.py` (ajuste de escopo selado, citado no brief).
3. Legível: a extração tira a duplicação entre as formas; a docstring do topo descreve o comportamento novo.
4/5. Falha fechada no pedido ilegível (rc 2 pelo `linhas_de_entrega`) e no brief sem selo ou editado (o `briefs_selados` compara o sha256). O vetor X5 pelos anteriores continua aberto (A1, S1).
7. Testes: X1, controle, volta, outra etapa, brief editado, X5 no brief achado, etapa de portão, `--brief`, sem brief e pedido ilegível. Falta o ramo de `Base:` diferente (A2).
11/12: não se aplica (sem teste de ausência mudado, sem falso de git/gh).

## Verificação
- ci: 19851bdadf6ac3fa34e62a28f8246e2fe0e54d6a verde
- `gh pr checks 1430`: run 49074334622 no head `19851bda`, suíte 10/10, instalação, passos, verificações longas, catraca (conferência) e teto de pulados `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, por desenho.
- Testes afetados: `python3 -m unittest tests.test_entrega_declarado_selado`, `Ran 11 tests ... OK`; `tests.test_selo_e_entrega.JanelaDaEntrega`, `Ran 6 tests ... OK`.
- Mutantes: `bin/forge-mutante --cobertura --base 8dfdee79`: as condições mudadas `bin/forge-check:4184`, `:4201` e `:4204` cobertas por ED1/ED1b, ED3 e ED4. A rodada da spec não executou (semáforo: load1/nproc 1.00 no teto 0.75); fica a do autor no PR (8 de 8 mortos).

## Achados
- A1 (bloqueante) bin/forge-check:4206 · X5 pela metade: só o brief achado confere Base e Base-sha; os anteriores entram na união sem isso, e o brief de uma branch velha (outro Base-sha) declara o arquivo fora: rc 0 com `ok (declarado no brief: hooks/)` (S1). Filtre os anteriores só na forma antiga, com teste.
- A2 (recomendado) tests/test_entrega_declarado_selado.py:91 · a metade `Base:` da guarda de bin/forge-check:4204 não tem teste nem mutante (ED4 troca só o Base-sha); um brief com `Base: homolog` e o mesmo Base-sha passaria sem ser visto.

## Sondas
- S1 · sem `--brief`, codigo; selados p1-dev-1 (Base-sha 000…0, `arquivos: hooks/`) e p1-dev-2 (Base-sha certo, `tests/test_x.py`); muda hooks/guarda.py · espera: rc 1 ou `confira` (X5) · obtido: rc 0, `escopo: ok (declarado no brief: hooks/)`

## Parecer
Reprovado. X1 está fechado e a refatoração mantém a forma `--pedido` igual, mas o requisito X5 do arquivo de ameaças (o escopo de uma entrega velha não declara na forma antiga) segue aberto pelo caminho que o próprio X5 cita, a união de `escopo_das_voltas`. Sugestão (A1): em `declarado_da_forma_antiga`, descartar o anterior cujo cabeçalho tem Base ou Base-sha diferente dos passados (ou passar um filtro ao `declarado_da_entrega` só nessa forma, para não mudar a `--pedido`, requisito (d)), com teste da sonda S1 e mutante da guarda nova. A2 vira cartão depois do merge.

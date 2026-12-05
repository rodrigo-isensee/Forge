---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 4e16966c58564835dda92e4f0c2cb94349166af1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1204, lote I-212 e ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO)

Etapa E1.349, rodada 3: revalidação da volta 2 (H3, `R-REVIEW`). As rodadas 1 (E1.333, reprovada) e 2 (E1.341, aprovada sobre `4e08ca8a`) estão no histórico do git deste arquivo.

- ci: 4e16966c58564835dda92e4f0c2cb94349166af1 verde via 13cff1db7e51459ebcc5a9e4a07ff7cbb6d292bc

O run 47479769061 do head 4e16966c falhou só na parte 3/10. A falha é de `NeutralidadeDoNucleo` sobre `docs/security/v049-entrega-escopo-lote.md`, um termo de stack no parecer da segurança, fora do código revisado. O commit seguinte, `13cff1db`, muda só esse parecer, e o run 47480976809 dele está verde: suíte 10/10, instalação, bateria (passos, python 3.14, verificações longas) e teto de pulados. A árvore de código é a mesma do `commit:`.

## Delta lido
`forge-check parecer delta docs/reviews/v049-entrega-escopo-lote.md`, intervalo `0796616..4e16966c`. O delta pede revalidação porque `bin/forge-check` mudou depois do parecer. Arquivos: `bin/forge-check:3839-3840` (guarda nova em `anexo_do_brief_do_portao`), `tests/test_conferencia_dois_pedidos.py` (testes S5 e S6, o helper `bug_do_qa_com_o_parecer` e as docstrings das sondas S1, S2 e S4) e `tests/mutantes/v049-entrega-escopo-lote-3.json` (EA-M15). O resto da branch foi lido nas rodadas anteriores. O critério não mudou, sem `critério mudou:`.

## Parecer
Aprovado. O A4 da segurança está fechado. `anexo_do_brief_do_portao` agora recusa logo no início o nome em `BUGS_DO_QA` (`docs/qa/bugs/`). Assim, um registro de bug do QA declarado no `arquivos:` do brief de QA não vira anexo do portão. Ele segue só pela E62.1 (`bin/forge-check:4186`), que exige o parecer conferido com o qa-engineer autor da volta. A guarda fica ao lado da recusa de `ACEITES_DO_USUARIO`, no mesmo formato. Usar a constante definida mais abaixo no módulo (linha 3936) é correto, porque ela é lida na hora da chamada.

- S5 (`test_bug_do_qa_declarado_pelo_portao_segue_fora`) reproduz a sonda da segurança: o bug declarado e gravado com o parecer segue fora do declarado. S6 é o controle, sem o bug no `arquivos:`.
- Há um mutante por guarda mudada (EA-M15, `if False`), e o teste dele é o de comportamento do ramo de falha, não leitura da fonte.
- O delta tem 2 linhas de código, dentro do teto H1. O commit `4e16966c` está em Conventional Commits e cita a etapa e o achado.

Verificação feita aqui:
- `python3 -m unittest tests.test_conferencia_dois_pedidos.AnexoDoBriefDoPortao`: 17 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote-3.json --ids EA-M15 --processos 1`: `EA-M15 · morreu · bin/forge-check:3839`.

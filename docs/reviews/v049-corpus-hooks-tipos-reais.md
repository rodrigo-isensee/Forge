---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-corpus-hooks-tipos-reais
commit: f993567e59bd639b39a57ec7cbcc3db366a800b5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1116, PR 1352, cartão CORPUS-HOOKS-COM-TIPOS-REAIS)

- ci: f993567e59bd639b39a57ec7cbcc3db366a800b5 verde

## O que foi lido
Diff `684ba709..f993567e` (1 commit): `tests/test_corpus_tipos_reais.py` (novo, 213 linhas) e `changelog.d/v049-corpus-hooks-tipos-reais.md`. Nenhum arquivo em `hooks/` mudou; 0 linhas de código (H1 dentro do teto). Lido também `hooks/recibo.py` (`rodada`, `de_conversa`, `fecha_fala`) para saber o que o corpus exercita.

## Checklist
- Escopo: 65 registros (26 tipos soltos, 30 subtipos de `attachment`, 9 de `system`), cada um em toda fresta da rodada nos dois casos (`cala` e `volta`), mais os 65 juntos no hook real em subprocesso com ambiente limpo e `-I`. Faz o que o E1.1115 pede.
- Cada tipo prova algo: sonda com `de_conversa` sempre verdadeiro derruba 67 casos (os 65 subcasos e os 2 do hook real); sonda com `attachment` de qualquer subtipo contado como conversa derruba 31 (30 anexos e o hook real), e essa mesma sonda passa verde em `tests/test_hook_recibo.py` (58 OK): o corpus cobre uma fresta que a suíte do recibo não cobria. Hook restaurado depois de cada sonda (`git status` limpo).
- Corpus dentro do módulo e não em `tests/transcricoes/`: aceitável, o `forge-testes --listar` mapeia o módulo pelo nome e o corpus vai junto.
- `test_corpus_tem_um_registro_por_tipo_do_transcrito_real` compara o corpus com as listas declaradas no próprio módulo (o levantamento não é reproduzível no CI, que não tem transcritos); serve de trava contra tipo que some do corpus, com mínimo de 60 afirmado.
- Neutralidade e dados: valores trocados por neutros (UUIDs zerados, `example.invalid`, `/projeto`, `dono/repo`, `conta`, `org`); sem e-mail, segredo, caminho de máquina nem termo de projeto. O teste `Neutralidade` do CI passou no head.
- Não afrouxa regra: nenhum hook, invariante ou regra mudou; só teste novo.
- Testes rodados um por vez (`FORGE_SUITE_PROCS=1`): `tests.test_corpus_tipos_reais` (3 OK), `tests.test_hook_recibo` (58 OK). Suíte inteira: CI do head verde, fora os checks que esperam o parecer.
- Commit limpo, Conventional Commits em português, fragmento de changelog presente.

## Achados
- A1 (recomendado) tests/test_corpus_tipos_reais.py:54 · Espaço no fim da linha em 54, 56, 79, 83, 86 e 88; nenhuma ferramenta do CI barra, mas suja diffs futuros. Sugestão: tirar na próxima mexida no módulo.

## Parecer
Aprovado no head f993567e. Teste só, sem mudança de hook, com corpus neutro; as sondas mostram que cada tipo prova o filtro `de_conversa` e que o corpus pega um defeito que a suíte existente deixava passar. A1 é recomendado e vira cartão depois do merge.

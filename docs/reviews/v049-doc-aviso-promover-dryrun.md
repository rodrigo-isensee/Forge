---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-doc-aviso-promover-dryrun
commit: 5c41df41c6bb17102365cc5ff7d0d8740834af4f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

## Achados
- A1 (recomendado) tests/test_docs_metodo_merge.py:45 · o teste só confere que o nome avisar_controle existe no script; se a mensagem do echo mudar, a doc fica velha e o teste segue verde. Afirme a frase do echo no bin/forge-fechar; as linhas 42 e 43 são redundantes com a 44.
- A2 (recomendado) docs/fechamento-integrador.md:108 · a frase não diz o outro ramo do avisar_controle: leitura que falha imprime "não consegui conferir se o diff toca caminho de controle", também sem mudar o código de saída.

## Sondas

## Parecer
Aprovado (E1.2055, PR 1466, 1.ª rodada). O diff (base c61cbc5a, 2 commits) acrescenta uma frase ao item "Promoção pela marca" de `docs/fechamento-integrador.md:108`, um teste em `tests/test_docs_metodo_merge.py:38`, a spec `tests/mutantes/v049-doc-aviso-promover-dryrun.json` e o fragmento `changelog.d/v049-doc-aviso-promover-dryrun.md`. Script sem mudança, como o item pede.

Conferência da frase contra `bin/forge-fechar`:
- `avisar_controle` (linha 2149) é chamado no ramo `--promover --dry-run` (linha 2199) depois dos passos P1 a P6 impressos, seguido de `exit 0`: "no fim" e "o aviso não muda o código de saída" batem.
- O diff vai de `base_efetiva(raiz, homolog_dry, sha)` (o `git merge-base` em `tests/catraca.py:196`) ao sha, com `homolog_dry` a `origin/homolog` local: bate com "desde o merge-base com a `origin/homolog` local".
- A lista é a `PROTEGIDOS` da catraca carregada conferida, e a mensagem diz "toca caminho de controle que a catraca protege; o rótulo afrouxa-regra do dono vai ser pedido", com a ressalva "salvo o já posto pelo dono no PR mesclado que mudou o arquivo, de mesmo blob": bate com a frase da doc (rótulo e ressalva).

Teste e mutante: o teste novo passa no head; a spec do arquivo de mutantes, aplicada à mão numa cópia (o `bin/forge-mutante` recusou pela carga da máquina, sem executar), remove a frase e o teste falha com `AssertionError` ('catraca' not found): o mutante morre. Sem linha de guarda de código mudada. Tamanho: 0 linha de código fora testes e docs, dentro do H1. Commits em Conventional Commits, em português. As regras R-FLUXO e R-REVIEW seguidas; nada de R-NEUTRO no diff.

- ci: 5c41df41c6bb17102365cc5ff7d0d8740834af4f verde
checks do PR 1466 no commit concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.
- suíte: rc=0 módulos=tests.test_docs_metodo_merge

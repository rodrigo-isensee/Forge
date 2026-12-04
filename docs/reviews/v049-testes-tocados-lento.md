---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-tocados-lento
commit: a0971417b7aaf13e2a260d8e800a3d93db49e542
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.212, PR 1183, TESTES-TOCADOS-LENTO-NO-SANDBOX, entrega E1.204)

Instância diferente do autor. Diff lido: `b4403ea8...a0971417` (`tests/test_testes_tocados.py` +28/-12, `changelog.d/v049-testes-tocados-lento.md` novo). Nenhuma linha em `bin/`; nenhuma asserção, laço ou piso mudou (conferido no diff: os `assert*`, `total >= 40` e o resto ficam iguais; só a origem do plano e dos textos muda).

- ci: a0971417b7aaf13e2a260d8e800a3d93db49e542 verde

`gh pr checks 1183` rc=0 no head `a0971417` (headRefOid igual ao Revisar-sha): as 10 partes da suíte (python 3.12), instalação (python 3.14), teto de pulados, árvore já provada na develop, catraca (conferência) e as baterias, todas `pass`; os `skipping` são os jobs de push na develop.

## Sondas

## Parecer
**Aprovado.**

1. Escopo: faz o que o cartão pede (o módulo mais rápido sem afrouxar asserção) e nada além; a pendência dos 89 s do `test_toda_varredura_...` está no PR como item fora do escopo (pede `bin/forge-testes`), sem código.
2. Correção do cache. `na_raiz` troca `textos_dos_testes` na cópia carregada; as funções do script o chamam pelo global do módulo, então o plano usa o cache. O cache só vale quando `Path(raiz) == RAIZ`; a raiz de brinquedo segue para o original. Os valores guardados (dict de textos, set de `importados`) não são alterados por quem os lê: no script, `fecho_de_importacao` só monta `{**lidos, **textos}` e testa pertença; no teste, `PlanoAfetados.textos` só é lido. Nenhum teste grava na árvore real (os `write_text` do módulo vão para `tempfile`/`self.dir`) e nenhum faz `mock.patch` na cópia `f`, então o `PLANOS_DA_RAIZ` global, chaveado só pelo caminho, não mistura planos de cópias diferentes.
3. O ataque do autor se sustenta, provado aqui: com `textos_dos_testes = functools.cache(original)` (cache para qualquer raiz), `tests.test_testes_tocados.Mapa` cai em `test_workflow_novo_sem_leitor_cai_na_completa` (FAILED, failures=1); com o código do PR, verde. A guarda de `Path(raiz) == RAIZ` tem, portanto, teste de comportamento do ramo; a spec de mutantes recusada pela ferramenta (arquivo de teste não se muta) está justificada no PR.
4. Testes rodados à mão (carga 1,69, abaixo de 8): `Mapa`, `QuemImporta`, `MapaCobreOQueOsTestesLeem` e `PlanoAfetados`, 39 testes OK em 16,8 s. A `MapaCobreImportacaoEVarredura` (cerca de 90 s) fica coberta pelo CI verde do head, sem rerrodar.
5. Tamanho (H1): cerca de 40 linhas, todas de teste, um comportamento só. Commit único em Conventional Commits em português, fragmento em `changelog.d/` presente, sem edição do `CHANGELOG.md`.

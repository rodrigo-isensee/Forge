---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-clone-forge-copia
commit: e04847613977f014b45b2fdf5266278f4d37bd5f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: salvar aceita o clone do forge-copia (PR 1388, E1.1424)

Escopo: diff `261ce0da..e0484761`. O que pesa para a segurança é `hooks/salvar.py:35` (FIXAS) e `:62` (`config_permitida`). O resto é teste, spec de mutante, mapa de testes e fragmento.

Gatilhos: hook que roda git fora do sandbox numa cópia escrita pelo agente (`hooks/salvar.py`), controle que analisa entrada (a config local da cópia).

## Conferência
- FIXAS (`hooks/salvar.py:35`) é um dicionário literal com 3 pares: `gc.auto=0`, `maintenance.auto=false` e `remote.origin.tagopt=--no-tags`. Em `:62` a chave passa só por `PERMITIDAS.fullmatch(chave)` (sem mudança) ou por `FIXAS.get(chave) == valor`. Chave fora do dicionário dá `None`, que nunca é igual a texto. O valor é comparado inteiro, sem normalizar. FIXAS só é usada em `:62`, e `PERMITIDAS` e `GIT_SEGURO` não mudaram: nada fora da lista passa a agir.
- Corpus próprio, 38 casos, rodado no salvar do head (`python3 -I`, repositórios descartáveis): 38 de 38 como esperado.
  - Passam só os 3 pares exatos, a duplicata igual, `[GC] AUTO = 0` (o git põe a chave em minúsculas) e `"0"` entre aspas (o git tira as aspas).
  - Recusados:
    - outros valores: `1`, `00`, `0k`, `-0`, `" 0"`, `"0 "`, `"0\nx"`, `true`, `False`, `no`, `0` em `maintenance.auto`, `--tags`, `--NO-TAGS`, `"--no-tags "`;
    - chave sem valor (forma booleana);
    - duplicata com outro valor;
    - chaves vizinhas: `remote.Origin.tagopt`, `remote.other.tagopt`, `gc.recentObjectsHook`, `gc.autoDetach`, `gc.x.auto`, `gc.auto0`, `maintenance.auto.x`, `maintenance.strategy`, `maintenance.prefetch.enabled`, `extensions.worktreeConfig`, `include.path`, `includeIf.*.path`, `remote.origin.uploadpack`, `remote.origin.tagopt.x`, `core.hooksPath`, `core.fsmonitor`.
- Contra os ataques de antes do código (E1.1406): o conserto é mais estreito que o proposto, porque prende chave e valor. A1, A3 e A6 continuam recusados. R2 foi cumprido: nada por prefixo, e a `CONFIG_PERMITIDA` do forge-copia não foi copiada. A2 e A7 deixam de existir: o valor hostil ou inválido agora é recusado. A8 não mudou: nenhum comando do salvar busca na rede.
- Os 3 valores aceitos só desligam alguma coisa (o gc automático, a manutenção automática e a busca de tags). Nenhum deles executa código ou abre rede.
- Teste novo: `python3 -I tests/test_salvar_clone_forge_copia.py` passou, 7 OK. O teste prende a lista ao que `bin/forge-copia clone` grava. Mutação oficial em `/root/.forge-contrib/mutante-1388.log`: o mutante de `tests/mutantes/v049-salvar-clone-forge-copia.json` (aceitar só pela chave, sem conferir o valor) morreu na guarda `hooks/salvar.py:62`.
- CI do head `e0484761` (`gh pr checks 1388`): tudo `pass` ou `skipping`. Só `bateria (espera parecer)` está pendente, e espera este parecer.

## Detalhe dos achados
Este PR não tem achado. Um risco **anterior** ao PR continua aberto: o `gc --auto` do `commit` do salvar roda fora do sandbox quando a cópia não tem `gc.auto` (E1.1406, R1, severidade média, explorabilidade não provada porque depende de uma corrida). Ele fica fora do delta e já está marcado para o PR 2 (`gc.auto=0` e `maintenance.auto=false` no `GIT_SEGURO`, `hooks/salvar.py:26`; histórico 13:53 do E1.1407). Por isso não é achado deste parecer. Com FIXAS, a config da cópia só consegue desligar o gc, nunca ligá-lo.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas usadas: git, gh e python (leitura e sonda local). `gitleaks` não foi usado: o diff não tem segredo nem config de credencial.

## Parecer
Aprovado: FIXAS deixa passar só as 3 chaves, cada uma com o valor exato, e nada fora da lista passa a agir.
- ci: e04847613977f014b45b2fdf5266278f4d37bd5f verde

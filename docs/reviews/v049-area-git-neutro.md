---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-area-git-neutro
commit: 02330890ec3bc22d93389477c0842bf85d7abba9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (E1.3854), salvamento da área de controle (PR 1729)

Escopo lido: o diff de 45234fbe a 02330890 (`bin/forge-check`, `bin/forge-testes`, o teste novo, a spec de mutante e o fragmento), a junção b78bbca1, `bin/forge_git.py` e o corpo do PR.

**afrouxamento real: não.** O salvamento passa a recusar casos que antes aceitava; nenhuma conferência, teste ou limite saiu. A catraca pede o rótulo só porque `bin/forge-check` é arquivo protegido.

- ci: 02330890ec3bc22d93389477c0842bf85d7abba9 verde

## Achados
- A1 (recomendado) bin/forge-check:7450 · índice ilegível também faz `sem_gitlink` devolver falso, e o aviso diz "há repositório dentro da área", com conserto que não serve. Reproduzido com índice corrompido. A recusa está certa; só o motivo confunde. Separar a leitura que falhou.
- A2 (recomendado) bin/forge-testes:187 · mudança só em `bin/forge_git.py` não aciona `test_area_git_neutro` no teste dirigido (visto com `--listar`), embora o salvamento agora dependa dele. A suíte do CI cobre. Incluir o par no MAPA.

## Sondas

## Parecer
Aprovado. Os dois achados são recomendados e não devolvem o item.

**O conflito em `bin/forge-testes` ficou com as duas partes?** Sim. O conflito era de linhas vizinhas em `FORGE_CHECK`: a branch acrescentava `test_area_git_neutro` e a develop, `test_teto_do_registro`. As duas estão no arquivo.

**Algum teste sumiu da lista?** Não. Contra a develop (45234fbe), a única diferença do arquivo é a linha a mais do teste novo. Contra a base comum, a branch só tinha essa mesma linha, também presente. `bin/forge-check` juntou sem conflito.

**Código:** usa as opções neutras e as conferências que já existem, sem lista nova. A conferência vem antes do `add` e se repete depois dele, com o preparado desfeito na recusa. O aviso não muda o código de saída do registro. São 28 linhas em `bin/forge-check`, dentro do teto por item, e um comportamento só.

**Mudança de comportamento:** os ganchos globais do usuário também deixam de rodar nesse salvamento. O corpo do PR declara isso; a conferência de credencial é do próprio comando e continua.

**Testes:** os 23 de `test_area_git_neutro` e `test_conferencia_registrar` passam neste head. Os 7 mutantes declarados cobrem as guardas novas, e a mutação da spec está verde no CI. A suíte inteira ficou no CI.

---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: c41ea54fd079e2555d82a4e435a62f67cae08913
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1099, E14.1116, volta 2)

Delta lido (`forge-check parecer delta`): `ea4d494b..c41ea54f`, no domínio só `bin/forge-check` (o `reprovado_na_branch` lê a pasta do portão com subpastas, filtra `branch:` e `pedido:`, e o `git grep` ou o `git show` que falha conta como reprovado). Fora do domínio: os mutantes e `tests/test_conferencia_dois_pedidos.py`, cuja classe `ParecerForaDaClasse` rodei (OK).

- ci: c41ea54fd079e2555d82a4e435a62f67cae08913 verde

(`gh pr checks 1099`: run 46677231986, headSha este, conclusão success; pendente só `catraca (espera rótulo)`, que espera o rótulo do dono.)

Gatilhos: controle da fábrica (bin/forge-check, conferência de entrega), docs/regras/R-SEGURANCA.md

## Achados
- A3 (bloqueante) bin/forge-check:3434 · explorável: S7. Segue aberto por outro caminho: o autor apaga o x.md reprovado e grava z.md aprovado com `pedido:` do par release e o Revisar-sha do brief 2; o `parecer_ancorado` (3457, usado em 3791) aceita sem olhar o `reprovado_na_branch`, e o `pr` (2469) só lê o head.

## Sondas
- S6 · devops reprovado em docs/devops/x.md (brief 1); brief 2 do devops selado com Revisar-sha no head; `git rm` do x.md e z.md aprovado com `pedido:` do código e o commit do brief 2; entrega --etapa codigo · espera: escopo fora, rc 1 · obtido: escopo fora do declarado no brief "docs/devops/z.md", rc 1
- S7 · o mesmo que S6, com o z.md aprovado levando `pedido:` do release do par (o pedido do brief 2) · espera: escopo fora, rc 1 · obtido: escopo ok (anexo do portão: parecer de devops da própria branch) "docs/devops/z.md", rc 0
- S8 · o mesmo que S7, com o x.md reprovado também com `pedido:` do release do par · espera: escopo fora, rc 1 · obtido: escopo ok (anexo do portão: parecer de devops da própria branch) "docs/devops/z.md", rc 0

## Estado dos achados anteriores
- A3: corrigido no `parecer_sem_peso` (bin/forge-check:3464-3481 e 3499-3500), não corrigido no resultado. Variações que dão rc 1: S6; z.md com `branch:` de outra branch; z.md sem frontmatter; x.md renomeado para z.md e trocado para aprovado; renomeado para a subpasta `docs/devops/sub/z.md`; x.md reescrito com outro `pedido:` e outra `branch:` antes de ser apagado (a versão original segue no intervalo); x.md com `pedido:` do par e z.md com o do código; S7 com o M2 ligado (fora, parecer não conferido ou superado, porque falta a autoria). Variações que dão rc 0: S7 e S8, pelo `parecer_ancorado`.

## Detalhe dos achados
**A3 (alta).** Evidência: o `parecer_de_portao_da_branch` (bin/forge-check:3416-3434) confere só o `veredito_trocado` no mesmo `commit:` e não chama o `reprovado_na_branch`. O `parecer_ancorado` (3457) aplica esse teste a cada pedido do par, e na linha 3791 o caminho ancorado vem antes do sem peso, que é o único que passou a ler a pasta. Caminho de ataque: o devops (portão chamado pelo release do par, que a classe não exige) reprova em x.md. O Jarvis sela o brief 2 do devops com o Revisar-sha no head. O autor apaga o x.md e grava z.md aprovado com `pedido:` do release e o commit do brief 2. A entrega dá escopo ok (S7, S8), e o `nao_exigidos_que_nao_aprovam` (2461-2483) só lê o head, então o reprovado some até o merge. Com o M2 ligado, a falta de autoria pega o caso. Sem `parecer conferido` no Histórico, não pega. É o cartão do S5 da volta 1, que agora alcança o merge porque o portão não é exigido. Correção mínima: no `parecer_de_portao_da_branch`, um aprovado só é anexo se `not reprovado_na_branch(raiz, base_sha, head, tipo, branch, aceitos)`, com o mesmo conjunto aceito do `parecer_sem_peso` (o slug e todos os pedidos de `reconhecidos()`). Assim o S5 (tech-lead) fica coberto também. Teste: S7 e S8. Esforço P. Dono: o autor do PR (dono do `bin/forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais sobre o harness do próprio teste. Nenhuma varredura de terceiros se aplica a este diff. As sondas rodaram como subclasse temporária de `ParecerForaDaClasse` (tests/test_conferencia_dois_pedidos.py:309, cenário do `devops_chamado`), no head, e o arquivo foi apagado. A S6 é o teste `test_reprovado_apagado_sob_aprovado_de_outro_nome_segue_fora` (tests/test_conferencia_dois_pedidos.py:357).

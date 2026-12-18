---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 3bece30f28e49284e6676ef7c22849b6c97119c8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2758, PR 1586, 3º corte da mescla automática, RB5), revalidação da volta 3

Revalidação no head `3bece30f`. Li só o delta do `forge-check parecer delta docs/reviews/v049-mescla-automatica-c3.md`, intervalo `91fb3d84..3bece30f`. No domínio entram `bin/forge-fechar`, `tests/test_fechar_automatico.py` e as duas specs `tests/mutantes/v049-mescla-automatica-c3*.json`.

afrouxamento real: não. O `--disparo` continua só com paradas, e a escolha do parecer agora é a do `forge-check pr`. O caminho manual não mudou.

## Parecer
Aprovado. Os dois achados da rodada anterior estão resolvidos.

**A1 (subpasta).** O `parecer_aprovado_puro` carrega o `forge-check` ao lado do script e usa as funções dele: `documentos(raiz, tipo, sha)` para a lista e `ler_frontmatter` para os campos. Com isso, a lista é a mesma do `forge-check pr`:
- só a raiz de `docs/<pasta>/`, por `rev-parse` e `ls-tree`;
- sem `README.md` nem `_*`;
- o texto chega com CRLF normalizado e as pontas aparadas (`textos_da_arvore`);
- o fecho `--- ` com espaço vale, pelo `strip`.

Conferi a regra de escolha contra `nao_exigidos_que_nao_aprovam` em `bin/forge-check:2660`. As duas usam o mesmo filtro (`campos` não nulo, `pedido` e `branch` iguais) e a mesma ordem, `sorted(key=a[:2])[-1]`. O caso da S1 anterior está coberto pelo teste da subpasta nas três pastas. Os testes de `bugs/` e `ameacas/`, de `_modelo.md` e `README.md` e os de CRLF e fecho com espaço cobrem as variantes. O teste da subpasta chama `self.setUp()` dentro do laço: cada volta parte de uma base nova, sem efeito no resultado.

**A2 (releitura).** O texto é lido uma vez, e os dois `die` da releitura saíram com o `campo_fm` e o `fm_do_texto`. A guarda do espaço opcional saiu da spec junto com a função que ela mutava, o que está correto: o espaço agora é lido pelo `ler_frontmatter`.

**Falha fechada.** Exceção no Python (pasta fora de `CONTRATOS`, import quebrado, `git` morto) dá rc diferente de 0, e o `|| die` para no passo 3c. Um frontmatter escolhido com erro que não seja chave repetida (sem fechamento, linha malformada, lista malformada) vira `erro` e para. A chave repetida em `parecer`, `aceite_usuario` e `bugs_*` vira `#2` e para. O `semfm` mantém a regra antiga: o `<nome>.md` da branch sem frontmatter só para quando não há outro candidato.

**Specs.** As guardas que mudaram de forma (leitura no head, `semfm`, fechamento, branch, pedido, ordem, todos os nomes, chave repetida) foram redeclaradas sobre o código novo. A guarda nova, a de que `_*` e `README` não vencem o vigente, tem mutante e teste do ramo de falha.

Ferramentas (citadas, sem refazer): os jobs `mutação (specs do diff)` das duas specs passaram no head, e o shellcheck faz parte da bateria verde. À mão, só os 5 testes novos de `test_fechar_automatico.Automatico`, em ambiente limpo: 5 OK em 9,98 s.

- ci: 3bece30f28e49284e6676ef7c22849b6c97119c8 verde
gh pr checks 1586 no head: todos concluídos e verdes, com mutação, instalação, catraca e suíte de 1 a 10; pendente só `bateria (espera parecer)`.

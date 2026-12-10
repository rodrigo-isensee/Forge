---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-diaria
commit: c0de9dcf25965aaca92600f8ccc7f76364cbd04f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.572, PR 1258, mutação diária sem root)

Instância diferente do autor (entrega E1.565). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `d2dd4dd2..c0de9dcf`, um commit (Conventional Commits em português): `tests/mutantes/lote-s1-scripts.json` (M8), `tests/mutantes/prepush-projeto-trava-3.json` (M15), `tests/test_prepush_so_docs.py` (+1/-1, ramo sem root de M18), `changelog.d/v049-mutacao-diaria.md`. Nenhum código de produção; dentro do teto H1. Um comportamento só: as três falhas da rodada de 05/12 que vêm de o diário rodar sem root.
- Guardas de produção mudadas: nenhuma; não há mutante novo a declarar.

## Checklist
1. Cartão MUTACAO-DIARIA-FALHA-6-RODADAS: a tabela spec por spec do corpo do PR tria as falhas das 6 rodadas, conserta as três com causa lida no código (M8, M15, M18) e deixa as demais como ideia, com a hipótese marcada como hipótese. Nem mais, nem menos.
2. Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok; sem mexer em `tests/config.json`.
3. M8: a justificativa sai do `guarda`, onde `bin/forge-mutante` não a lê, para o campo `equivalente` (linhas 155, 364-388); mantém o `testes`, então o diário roda o teste e confirma o equivalente (linha 1048: sobreviveu vira `equivalente`, rc 0). Como root o resultado é o mesmo: a pasta do teste é do próprio root e o `[ -O . ]` não distingue.
4. M18: `"/"` com `${XDG_RUNTIME_DIR%/}` (hook, linha 193) vira `""`, que `pasta_confere` (linha 190) recusa pelo `-d` antes do `-O`; o teste sem root nunca provava o dono. `/usr` (root, 755, sem escrita alheia) só cai pelo `-O`: no mutante a pasta passa, a trava vai para `/usr/forge-prepush-<uid>.lock` e o envio falha. Lido no código; não reproduzível aqui (o sandbox só mapeia o uid 0, o `chown` dá `Invalid argument`), quem confirma é o diário depois do merge, como o PR diz.
5. Escolha de tirar o `testes` do M15 ao declará-lo equivalente: correta pela ferramenta. Com `testes`, o diário (sem root) daria `equivalente` (rc 0), mas toda execução como root (a do autor no devcontainer, pelo V2, quando um diff no `pre-push` seleciona a spec) daria `inválido` (rc 2, linha 1049-1050), barrando o autor sem defeito. Sem `testes`, o mutante não roda em ambiente nenhum (linha 1017) e a condição fica `só equivalente · não provado` no `--cobertura` (linha 745-746) se a linha mudar de novo, o que força quem a mexer a reprovar o caso. O custo é perder a prova de mutante do `[ ! -O "$fd" ]`; o teste de comportamento do ramo de falha segue, como root. Não é afrouxamento de regra: a guarda não muda e o teste fica. A frase "a prova fica la" no `equivalente` exagera (ver A1), e a ferramenta não tem forma de dizer "equivalente só sem root" (ver Melhoria no relatório).
7. Testes: o teste que cai sem o conserto é o próprio M18 (o mutante passa a morrer sem root); `tests.test_prepush_so_docs.TravaDaChecagem` verde como root.
11/12. Sem teste de ausência nem falso de `git`/`gh` novo.
- Corpo do PR: ataques 1 a 4 com o teste de cada um e o limite (sem rodar sem root) declarado.

## Verificações
- `python3 -m unittest tests.test_prepush_so_docs.TravaDaChecagem`: `Ran 11 tests`, `OK (skipped=2)` (como root).
- Sonda de `pasta_confere`: `""` dá recusa no original e no mutante M18 (o `"/"` antigo não distinguia).
- Mutantes: não rodados aqui (a mutação é do CI, por ordem do brief).
- `forge-check pr v049`: classe C (teste de controle `tests/test_prepush_so_docs.py`), review, QA e segurança.
- ci: c0de9dcf25965aaca92600f8ccc7f76364cbd04f verde
- `gh pr checks 1258`, run 47549160077 (`headSha` c0de9dcf conferido, `completed success`): suíte 10/10, instalação, verificações longas, teto de pulados, catraca (conferência) verdes; pendente só `bateria (espera parecer)`.

## Achados
- A1 (recomendado) tests/mutantes/prepush-projeto-trava-3.json:26 · o `equivalente` do M15 diz que como root o teste o mata "e a prova fica la", mas sem `testes` o forge-mutante nunca roda o M15; trocar por "o teste de comportamento do ramo cobre o caso como root; sem mutante rodado".

## Parecer
Aprovado. Os três consertos atacam a causa lida (falta do campo, ramo inalcançável sem root, teste que caía antes do dono), sem tocar código de produção, com CI verde no head. Tirar o `testes` do M15 é o único jeito de a spec passar como root e sem root com a ferramenta de hoje; A1 é só a precisão da justificativa e vira cartão depois do merge.

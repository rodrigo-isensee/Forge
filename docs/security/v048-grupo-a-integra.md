---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-integra
commit: 92bbd953c0feaa1e72d894a6895e011d5d5625a7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (PR 1135, E14.1368, revalidação da volta 1)

A 1ª rodada (E14.1358, sobre `21121a6d`, aprovada e sem achados) fica no git. Aqui registro só o delta.

## Gatilhos
Gatilhos: controle do Forge (a conferência da entrega aceita o merge de branch de item com brief selado).

## Resumo
- ci: 92bbd953c0feaa1e72d894a6895e011d5d5625a7 verde. O run CI 46874740883 nesse sha terminou com 18 jobs `success` (suítes 1/10 a 10/10, instalação, baterias) e 5 `skipped` (os jobs de push na develop). Catraca 46874740735 `success`. Os commits seguintes (`69f7bb7d` e `2c23e538`) são só pareceres: `git diff 92bbd953 HEAD -- bin tests hooks scripts .githooks .github` sai vazio. A bateria (pareceres) e as catracas de `gh pr checks 1135` dependem dos pareceres e do rótulo.
- Delta lido (`forge-check parecer delta`, `21121a6d..2c23e538`): no domínio só `bin/forge-check`, e lá só a docstring de `juncao_de_item_selado` (`bin/forge-check:2855-2860`). O regex, a condição e a chamada (`:2890`) não mudaram. Os testes e os mutantes das cláusulas ficam fora do domínio.
- A docstring nova diz que o assunto é texto do autor e não prova a origem do merge, e que a exceção vale porque o escopo segue inteiro. Isso fecha a observação da 1ª rodada (S2). A afirmação confere com o código: os arquivos trazidos (`merge^1..merge`, resolução de conflito inclusa) seguem em `arquivos` e passam pela conferência arquivo a arquivo.
- Não há merge no intervalo (`git log --merges 21121a6d..HEAD` sai vazio). O conflito resolvido à mão não deixou commit de merge na branch.
- Rodei `tests.test_selo_e_entrega.JuncaoDeItemSelado` na cópia de revisão: 13 testes OK. Na 1ª rodada eram 7, e os novos cobrem uma cláusula cada.

Achados da rodada anterior: nenhum. Delta: nenhum achado novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As ferramentas de varredura de segredos e de SAST não estão no PATH (lacuna já registrada). A revisão do delta foi manual.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-worktree
commit: a29916d73904a64dc8cefdd35ac75929e97828bb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (E1.2954, PR 1600, revalidação do corte 1 do WORKTREE-REMOVE-LIMPAR-E-FECHAR)

## Achados
- A2 (recomendado) bin/forge-copia:706 · o .lixo nasce em dirname(real); cópia aninhada abaixo de wt/ deixa a sobra de um rmtree falho num .lixo que o terminar_lixo do varrer --apagar não lê; cartão depois do merge (mantido da 1.ª rodada)
- A3 (recomendado) bin/forge-copia:712 · o limpar não pega a trava do varrer --apagar (travar, linha 1102): um terminar_lixo concorrente pode apagar no .lixo a pasta trocada antes de ela voltar ao nome; cartão depois do merge (mantido da 1.ª rodada)

## Parecer
Aprovado. Revalidação só do delta (`forge-check parecer delta`), lido: intervalo ac4892b4..a29916d7, um arquivo no domínio, tests/mutantes/v049-copia-limpar-worktree.json, que ganha o bloco `isentas` com a guarda apagada bin/forge-copia:670(base), o returncode do `git worktree remove`, e o motivo: guarda substituída pela remoção pelo descritor, cujas guardas têm mutante nesta mesma spec. Nenhum código mudou.

A1 (bloqueante da 1.ª rodada) resolvido: `bin/forge-mutante --cobertura --base dd93e13f1457f6d8df2130c3a25dc02c361a9b7c` no a29916d7 sai 0 e lista a linha 670(base) como `isenta`, com as guardas novas (681, 702, 704, 707, 714) cobertas; a `catraca (conferência)` do novo head está verde. A isenção é correta: a linha não existe mais no head e o ramo de falha que ela tratava passou ao `if fica` e ao `except OSError` da remoção pelo descritor, já cobertos por mutante com teste do ramo de falha.

afrouxamento real: não. A isenção declara uma guarda apagada junto com o código que ela protegia; nenhuma regra, invariante, teste ou mutante sai, e as guardas que a substituem seguem com mutante.

Segurança: aprovada no ac4892b4 (docs/security/v049-copia-limpar-worktree.md); o delta não toca código. A2 e A3 seguem recomendados, como cartão depois do merge.

Regras ferramenta (citadas, sem refazer): mutação das duas specs do diff verde no CI do a29916d7; suíte de 10 partes verde. Rodado aqui: `python3 -m unittest tests.test_forge_copia` (170 testes, OK).

- ci: a29916d73904a64dc8cefdd35ac75929e97828bb verde
gh pr checks 1600 no a29916d7 (runs 50507694730 e 50507694754): tudo verde fora o check que espera o parecer.

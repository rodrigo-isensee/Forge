---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-merge-so-merge-commit
commit: fded344391e998cc7fb2ada1874d863cae03f2fe
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, merge só por merge commit na develop e na homolog (PR #1009), revalidação das voltas 1 e 2

E14.382 (tech-lead): [branch melhoria/v048-merge-so-merge-commit] review delta das voltas 1 e 2 do #1009 (até fded3443: ambiente do git, medida do corpus, R-FLUXO e ADR 0012 para merge commit) (E14.382).

## Verificação
- Delta lido (`forge-check parecer delta`): d08bfc54..fded3443, sem o que veio da develop: tests/test_hook_parecer.py, tests/apoio_volta_unica.py, tests/provas/v0479-corpus-custo.md, docs/regras/R-FLUXO.md, docs/adr/0012-main-por-merge-commit.md. Já lido na 1ª rodada: o restante (hooks/parecer.py, fixtures, specs de mutante, test_hooks.py).
- A1 resolvido: o ambiente do git do teste sai de `ambiente_git.sem_manutencao` (tests/test_hook_parecer.py:30), usado nas três chamadas do git e no `mock.patch.dict`. `python3 -m unittest tests.test_hook_parecer tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico`: 7 testes, OK (a S1 da 1ª rodada passa).
- A2 resolvido: a medida vai de 6090571 (a develop em 31ddb406, que já trazia o SEG-GIT-NEUTRO-UNICO) para 6092831, +2260, a mesma diferença medida no d08bfc54 sobre a base 1bc33680. Linha de histórico em tests/apoio_volta_unica.py:236 e prova com os dois logs em tests/provas/v0479-corpus-custo.md, "MERGE-SO-MERGE-COMMIT-NA-DEVELOP". Total +22352 sobre 5897219 (0,379%), abaixo de 0,5%; subprocessos 4607, sob o teto de 4631. A parte 4/5 do CI passa no head.
- A3 resolvido: R-FLUXO:18 passa a "`develop` e `homolog` por merge commit (dono, 29/11)", e não sobra outro "squash" na regra. A ADR 0012 ganha nota datada que cita literalmente a DECISÃO DO DONO de 2026-11-29 09:05 (confere com a linha 189 de docs/pedidos/v048.md), anula a frase "A `develop` continua por squash" e o argumento derivado dela e traz critério de reversão. A recusa do hook (hooks/parecer.py:391 e 394, em nome do R-FLUXO) agora bate com a regra e com a ADR.
- Invariante da main intacto: R-FLUXO:17 e :18 mantêm a `main` por merge commit, mesclada só pelo usuário (`R-MAIN`); a nota da ADR repete isso.
- Afrouxamento declarado no título do PR: `[afrouxa-regra: R-FLUXO e ADR 0012, develop e homolog só por merge commit, decisão do dono de 29/11]`.
- A4 da 1ª rodada (bin/forge-fechar com `--squash` na develop) virou cartão, com o arquivo em outro PR; fora deste delta.
- Mutantes: o delta não muda guarda (só teste, medida e documentação); as specs da 1ª rodada valem.
- Commits do delta: 5, mais o merge da develop; Conventional Commits em português, com a etapa.
- ci: fded344391e998cc7fb2ada1874d863cae03f2fe verde
- CI lido em `gh pr checks 1009` (rc=0), run 46263961890 no fded3443: as cinco partes da suíte, instalação, bateria e catraca passam.
- hooks/parecer.py é protegido: o merge ainda pede o rótulo do dono; o PR segue em rascunho e sem rótulo.

## Parecer
Aprovado. Os três bloqueantes da 1ª rodada estão resolvidos no head fded3443: o teste usa o ponto único do ambiente do git, a medida do corpus sobe com prova e fica abaixo de 0,5%, e a regra e a ADR passam a develop e homolog só por merge commit pela decisão do dono, coerentes com a recusa do hook e sem mexer na main. CI do head verde.

---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-nucleo-texto
commit: 918027d2e6ac3fae28ed53921961ec2eb127f2a6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.862, PR 1074, APROVADO-SEGUE-RECOMENDADO-SEPARADO)

Escopo: 1.ª rodada, só o diff `e83f6403...918027d2` (1 commit, 9 arquivos, só texto, teste e spec de mutante; sem linha de código contada para o teto H1).

## Verificadores
- ci: 918027d2e6ac3fae28ed53921961ec2eb127f2a6 verde (`gh pr checks 1074`: suíte 1/5 a 5/5, bateria (passos), bateria (python 3.14), bateria (verificações longas), instalação, catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, que espera os pareceres)
- teste afetado: `python3 -m unittest tests.test_achado_teto_doc` · `Ran 15 tests ... OK`
- mutantes: `bin/forge-mutante tests/mutantes/v048-nucleo-texto.json` · rev=918027d2e6ac, M1 a M7 `morreu` (7/7), um por frase mudada que o pedido exige

## Leitura
- Requisito (E14.833): R-REVIEW ganha "aprovado segue sozinho para a junção" (Uma passada) e "O cartão vai às ideias, fora do pedido do dono"; os dois entram em `invariantes` de `tests/config.json`, só acréscimo, nenhum trecho sai; título do PR com o destaque `[invariante: ...]`. Jarvis passo 8, tech-lead (Achados e item 5), qa-engineer (Achados) e `trabalho-em-paralelo` D2 alinhados. Atende.
- O que saiu para o saldo zero: rótulos de rastreio `(G1.2)`, `(AQ-5)` e o caminho completo de `rigor-por-classe.md`; nenhuma regra apagada; invariantes antigas seguem presentes (a suíte do CI e a catraca confirmam).
- Commit único em Conventional Commits, fragmento `changelog.d/v048-nucleo-texto.md` presente, `CHANGELOG.md` e versão intocados; neutralidade sem termo do projeto de origem.

## Achados
- A1 (recomendado) docs/regras/R-REVIEW.md:16 · "às ideias" não diz onde fica a lista: o modelo de projeto (templates/projeto/docs/kanban/) só tem entregas.md, historico.md e melhorias.md; num projeto, o agente não acha o destino. Nomear o arquivo (ou criá-lo no modelo) num cartão.
- A2 (recomendado) docs/regras/R-REVIEW.md:14 · "aprovado segue sozinho para a junção" pode ser lido como dispensa do rótulo afrouxa-regra que só o dono aplica (R-CONTRIB); vale um "salvo o rótulo do dono" quando houver saldo no orçamento.

## Sondas

## Parecer
Aprovado. A mudança faz o que a E14.833 pede, sem regra removida, com os trechos novos protegidos por invariante, teste de comportamento do texto em cada arquivo que decide a junção ou o destino do recomendado e 7/7 mutantes mortos. A1 e A2 são `recomendado` e viram cartão nas ideias depois do merge (`R-REVIEW`).

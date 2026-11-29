---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-merge-so-merge-commit
commit: d08bfc5434a14f52ced35ac66e392993849b8c27
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, merge só por merge commit na develop e na homolog (PR #1009), 1ª rodada

E14.361 (tech-lead): [branch melhoria/v048-merge-so-merge-commit] review do PR PR 1009, 1ª rodada no head d08bfc54 (E14.361).

## Achados
- A1 (bloqueante) tests/test_hook_parecer.py:22 · `AMBIENTE_GIT` montado à mão, fora do ponto único `ambiente_git.sem_manutencao` (usos nas linhas 50, 110 e 115): `test_ambiente_git...test_nenhum_modulo_roda_git_sem_o_ponto_unico` falha no CI (parte 3/5) e aqui. Sugestão: montar com `sem_manutencao({...})`.
- A2 (bloqueante) tests/apoio_volta_unica.py:233 · o corpus nos dois hooks passa do teto de trabalho: 6092245 aqui e 6093291 no CI contra 6089985; `test_corpus_nos_dois_hooks` falha (parte 4/5). Sugestão: subir a medida com a linha de histórico e a prova em tests/provas/v0479-corpus-custo.md, como os itens anteriores.
- A3 (bloqueante) docs/regras/R-FLUXO.md:18 · a regra que a recusa cita diz "develop por squash" (ADR 0012, decisão do dono de 2026-10-16); o hook recusa squash na develop em nome do R-FLUXO sem mudar a regra nem a ADR. Sugestão: atualizar "Métodos de merge" e pôr nota datada na ADR 0012 com a ordem do dono, neste PR.
- A4 (recomendado) bin/forge-fechar:223 · o fechamento oficial segue com `metodo=--squash` na develop e roda o `gh pr merge` em subprocesso, fora do hook: a ordem vale só para o `gh pr merge` direto. Cartão: forge-fechar com `--merge` na develop.

## Sondas
- S1 · `python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico` no d08bfc54 · espera: OK · obtido: FAILED, `test_hook_parecer.py:110/50/115: AMBIENTE_GIT não é montado com sem_manutencao`
- S2 · `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` no d08bfc54 · espera: OK · obtido: FAILED, `6092245 interpretador, acima do teto de 6089985 (medida 6089985 mais o ruído 0)`

## Verificação
- Escopo: um comportamento (o método do `gh pr merge` com base develop ou homolog), como o cartão E14.306 pede ("recusa ou avisa"). `--squash` e `--rebase` recusam, e sem método só aparece o aviso (`systemMessage`, saída 0). O gh fora de terminal já exige o método, então o aviso não deixa passar squash nenhum.
- Mensagem: `gh pr merge <branch> --merge --match-head-commit <sha do head conferido>`, com o nome da branch do PR (o PR só por número segue recusado antes pelo R-CONTRIB). Na promoção, `gh pr merge develop --merge ...` bate com a homolog por merge commit (R-FLUXO:18 e `forge-fechar --promover`, linha 1532).
- Falso positivo: fora de projeto (`hook.projeto` sem raiz) sai antes, sem mudança. O `--repo` de outro repositório segue o fluxo normal do hook, o mesmo da conferência do parecer. O merge só de documentação passa pelo `verificar` e depois confere o método, como qualquer merge na develop: isso é a regra, não falso positivo. A fixture passou a `--merge` e libera. Uma base fora de develop e homolog não confere o método (teste e M8).
- Ordem: a conferência do método vem depois do `verificar` (sem parecer, a recusa R-REVIEW sai primeiro) e, na promoção, no lugar do `return` (M13, M14).
- Leitura do método: as opções com valor são puladas, o grupo de curtas é lido letra a letra até a letra que leva valor, a leitura para no `--` e `--squash=false` não conta. Bate com o `gh pr merge --help` (`-m`, `-s`, `-r`).
- Tamanho (H1): hooks/parecer.py com uns 50 de código no diff; dentro do teto.
- Testes do item: `python3 -m unittest tests.test_hook_parecer`, 6 testes, OK. As fixtures mudadas acompanham (`--squash` vira `--merge` nas de liberação; promoção com o aviso).
- Mutantes: `bin/forge-mutante` nas duas specs, E14306-M1 a M14 morreram; o M6 de `tests/mutantes/v0478-guardas-parecer.json` realinhado também morreu; `--cobertura --base 1bc33680` cobre as linhas de guarda 367 a 393, 1227, 1233 e 1318.
- Commits: 5, Conventional Commits em português, com a etapa; changelog em fragmento.
- CI do head lido em `gh pr checks 1009`: `suíte (python 3.12, parte 3/5)` e `suíte (python 3.12, parte 4/5)` falham (A1 e A2, reproduzidos em S1 e S2); o resto passa ou foi pulado. Sem CI verde, sem linha `ci:` e sem aprovação.
- hooks/parecer.py é protegido: o merge ainda pede o rótulo do dono (o PR segue em rascunho e sem rótulo).

## Parecer
Reprovado. O comportamento está certo, bem testado e com todos os mutantes mortos. Mas o CI do head está vermelho por dois testes que o item quebra (A1, A2), e a regra que a recusa cita ainda manda squash na develop (A3). A4 é recomendado e vira cartão depois do merge.

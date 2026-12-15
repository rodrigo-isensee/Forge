---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-atualizar-help
commit: 7096e2a5067ad8442c413c3d301ba7b1dd002d18
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2399, PR 1534, revalidação da volta E1.2393)

## Sondas

## Parecer
Aprovado. Revalidação só do delta (H3): `forge-check parecer delta docs/reviews/v049-conformidade-atualizar-help.md` leu o intervalo 2637561e..3d3c541a e, no domínio do review, `changelog.d/v049-conformidade-atualizar-help.md`, `hooks/conformidade.py`, `tests/mutantes/v049-conformidade-atualizar-help.json` e `tests/test_conformidade_verde.py`. Nada fora disso foi relido.

- A1 anterior (recomendado, comentário sobre env e nohup): resolvido. A ajuda agora passa só quando o comando escrito, sem as atribuições (`originais`), começa pelo próprio programa (`escritas[:1] == palavras[:1]`, `hooks/conformidade.py:4263`). Atrás de `env`, `nohup` ou `xargs` a recusa segue, e o comentário em `:4263-4264` diz isso, agora com verdade. A docstring de `atualizacao` descreve o parâmetro novo.
- Correção: o `xargs -I --help` (S1 e S2 da segurança) trocava a ajuda pela entrada; com a condição nova, as 5 variantes da troca e `env`/`nohup` caem na recusa. O ramo `busybox` chama `atualizacao` sem `escritas`, então a ajuda por applet também segue recusada; é o lado seguro.
- Custo: o passo novo roda só dentro do ramo que já ia recusar (CORPUS-CUSTO-CONTADOR), sem mudança no caminho comum.
- Tamanho: 2 linhas de código mudadas e 1 de docstring, um comportamento (H1).
- Testes: 7 casos novos em `ATUALIZACAO_AINDA_RECUSADA` (as variantes do xargs, `env` e `nohup`), com o piso subido para 20. Commits na ordem teste vermelho, correção, mutante, em Conventional Commits em português. O fragmento do changelog foi atualizado.
- Guardas: a única linha de guarda mudada (`hooks/conformidade.py:4263`) tem três mutantes em `tests/mutantes/v049-conformidade-atualizar-help.json`: o antigo, com o `de` ajustado; um que tira o operando novo; um que tira o `so_ajuda`. `forge-mutante --cobertura --base 2637561e` diz "coberta" com os três. A mutação local não rodou: o semáforo saiu 3, com a máquina acima do teto de carga (load1/nproc 1.00). O check `mutação (specs do diff)` passou no CI do Revisar-sha.
- Rodei à mão os testes do item, `tests.test_conformidade_verde` nas classes `AjudaDaAtualizacao` e `SoAjudaPelaFuncao`: 5 testes OK.

- ci: 7096e2a5067ad8442c413c3d301ba7b1dd002d18 verde
Run 49637275637: todos os jobs do Revisar-sha terminaram com sucesso (as 10 partes da suíte, a instalação, a mutação e o teto de pulados). Ficam fora a `catraca` e a `catraca (conferência)`, que esperam o parecer.
- suíte: rc=0 módulos=tests.test_conformidade_verde

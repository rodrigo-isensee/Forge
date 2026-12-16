---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 2be91460d7105539cd820b7cc7bc0f1006de6222
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2556, revalidação da volta 7)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

- ci: 2be91460d7105539cd820b7cc7bc0f1006de6222 verde

`gh pr checks 1558` no head 2be91460 (runs 49857623506, 49857623513, 49857623562, todos `success` nesse sha): 27 pass, 5 skipping, pendentes só `bateria (espera parecer)`, `catraca (espera rótulo)` e `catraca (conferência)`, que esperam o parecer ou o rótulo.

Delta lido (`forge-check parecer delta`, 4b2b3c52..2be91460): no domínio, só `bin/forge-check:11390`, `FORMA_DE_SHELL["raiz"]` passa a exigir `/` ou `~` no início (vale na geração, por `valor_de_shell_seguro`, e no molde da cópia do parecer). Fora do domínio, os dois testes novos e o mutante em `tests/mutantes/v049-selar-repositorio-6.json`. Rodei `tests.test_selo_repositorio` aqui: 49 testes OK. Com o mutante desse arquivo aplicado (a forma antiga da raiz), os dois testes novos falham, e o arquivo volta limpo depois.

Achados anteriores:
- A7: fechado. S15 refeita: a cópia `-f` (e `-b`) dá rc=1 ("diverge do Revisar-sha"). Sem `Repositório:`, o `git -C` com `-x` ou `--git-dir=/x` reprova na função.
- A6, A5 e A2 do review: seguem fechados. S1 a S14 estão no módulo, que passou inteiro.
- Legítimos: o brief gerado sem edição dá rc=0 ("campos derivados em dia").

## Achados
- A8 (recomendado) bin/forge-check:11390 · não explorável: a raiz aceita `~` seguido de nome (`~-`, `~root/x`); o shell expande para `$OLDPWD` ou a home de outro usuário. Só muda onde a worktree fica, nunca o commit-ish (o sha segue literal no fim). Formato extra, para item próprio.

## Detalhe dos achados
**A8, gravidade baixa (formato extra, não bloqueia o principal).** Sondas: a cópia `~-`, `~root/x` e `~-f` e o `git -C ~-` sem `Repositório:` dão rc=0 no selo. O agente seria o mesmo do A7 (quem escreve o brief antes do selo), mas sem ganho: o último argumento do `worktree add` segue o Revisar-sha literal e o `-b` segue o sufixo dele, então a branch do parecer nasce no commit certo; `~-` sobre pasta não vazia faz o git falhar, e `-C` em outro repositório com o mesmo sha dá o mesmo conteúdo. A geração (`copia_sugerida`) escreve sempre caminho absoluto, então nenhum legítimo começa com `~`.

Correção mínima (P), em item próprio: no molde da cópia do parecer, aceitar só `/` no início (ou `~/`, nunca `~` seguido de nome); teste com `~-` e `~root/x` dando rc=1. Dono: o autor do PR (dev do `forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A suíte rodou no CI (linha `ci:` acima, verde). Aqui rodei `tests.test_selo_repositorio` (49 OK), o mutante do arquivo novo de `tests/mutantes/`, a S15, a cópia `-b`, o `git -C` sem `Repositório:` em oito grafias, as formas com `~` e o legítimo. Ferramentas: leitura do código e git local. Nenhuma varredura externa se aplica.

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 3170880d91f12c97be2c15d88db10c4b873e76f0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2556, revalidação)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

- ci: 3170880d91f12c97be2c15d88db10c4b873e76f0 verde

`gh pr checks 1558` no head 3170880d, run 49809757281: suíte 1-10/10, mutação (as 5 specs), instalação, bateria (passos, pareceres, verificações longas, python 3.14), teto de pulados e catraca (conferência) em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Delta lido (`forge-check parecer delta`, fe8b210b..3170880d): no domínio, `bin/forge-check` (`copia_fora_do_sha`: só as linhas com `COPIA_NO_CODIGO`; com `Repositório:` e sem a linha, reprova; último argumento do `worktree add` e fim do sufixo em qualquer grafia) e `skills/checagem-do-brief/por-tema.md` (coerente com o código). Sondas refeitas sobre o fixture `Base` de `tests/test_selo_repositorio.py`, por script fora do repositório, com a etapa `seguranca`.

Achados anteriores:
- A5: corrigido. S7, S8 e S9 refeitas dão rc=1 com "diverge do Revisar-sha"; os dois legítimos (sem edição, e branch que anda sem edição) dão rc=0 e o corpo segue o head novo. A guarda do A2 do review (linha reescrita) reprova; sha omitido também reprova. A mesma família segue aberta na fronteira do token: virou o A6.

## Achados
- A6 (bloqueante) bin/forge-check:12363 · explorável: S10. O último argumento só é lido se colado à crase de fecho. Espaço antes da crase, linha sem crase de fecho ou `&& echo <Revisar-sha>` no fim passam com rc=0 e o git cria a cópia na develop (S10, S11, S12); sufixo `-parecer-` apagado também passa.

## Sondas
- S10 · gerar --codigo-em A; na linha da cópia, o Revisar-sha antes da crase trocado pelo sha da develop seguido de espaço; brief selar --sem-selar · espera: rc=1, diverge do Revisar-sha · obtido: rc=0, "campos derivados em dia"
- S11 · gerar --codigo-em A; o Revisar-sha e a crase de fecho trocados só pelo sha da develop (linha sem crase de fecho); brief selar --sem-selar · espera: rc=1 · obtido: rc=0, "campos derivados em dia"
- S12 · gerar --codigo-em A; o Revisar-sha antes da crase trocado por `<sha da develop> && echo <Revisar-sha>`; brief selar --sem-selar · espera: rc=1 · obtido: rc=0, "campos derivados em dia"

## Detalhe dos achados
**A6, gravidade baixa.** Mesmo agente e mesmo ganho do A5: quem escreve o brief antes do selo (o Jarvis, por erro de modelo ou instrução injetada) aponta a cópia do parecer para outro commit e o selo diz "em dia"; o revisor revisa a develop e grava `commit:` com o Revisar-sha. A regex de `:12363` exige o token colado à crase; quando não há esse token (S10, S11), o conjunto fica vazio e nada diverge. S12 mostra que "último argumento" não é o commit-ish do git quando há mais de um comando na crase. O mesmo vale para `:12364`: sem `-parecer-` na linha, o conjunto de sufixos é vazio e passa. O docstring promete "só o literal passa"; a ausência do que comparar não pode valer como acerto.

Correção mínima (P): na linha da cópia (a de `COPIA_NO_CODIGO`), extrair o comando entre `worktree add ` e a crase de fecho (sem crase, reprova) e exigir que ele case por inteiro com a forma de `linha_da_copia_local` para parecer: `--no-track -b <branch>-parecer-<papel>-<sha[:12]> <cópia> <sha>`, com um só espaço entre os tokens e nada depois do sha; qualquer outra forma reprova. Isso cobre S10, S11, S12 e o sufixo apagado sem lista de grafias. Testes: S10, S11 e S12 como casos, mais o sufixo apagado. Dono: autor do PR (dev do `forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não rodei a suíte, que rodou no CI (linha `ci:` acima). Aqui rodei só as sondas S7 a S12, o sufixo apagado, o sha omitido e os dois legítimos. Ferramentas: leitura do código e git local; nenhuma varredura externa se aplica.

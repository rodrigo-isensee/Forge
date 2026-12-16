---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: fe8b210b9ef58f46bbb2299429776ed8d626e1b0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2539, revalidação)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

- ci: fe8b210b9ef58f46bbb2299429776ed8d626e1b0 verde via 4ffd63bad9e11df11bcb38d045105cf10f507d8b

`gh pr checks 1558` no head 4ffd63ba (só `docs/reviews/` depois do Revisar-sha), run 49782757656: suíte 1-10/10, mutação (as 4 specs), instalação, bateria (passos, pareceres, verificações longas, python 3.14), teto de pulados e catraca (conferência) em pass; pendente só `bateria (espera parecer)`.

Delta lido (`forge-check parecer delta`, 5cf70202..fe8b210b): no domínio, `bin/forge-check` (`copia_fora_do_sha` nova, chamada nos dois retornos de `corrigir_revisar_sha`, `:12336` e `:12347`; `COPIA_NO_CODIGO` ancorada no texto de `linha_da_copia_local`) e `skills/checagem-do-brief/por-tema.md` (uma frase, coerente com o código). A âncora nova do `git -C` troca o falso positivo do exemplo pela exigência do texto gerado; quem reescreve a linha inteira já está fora do que o selo modela, sem achado. Sondas refeitas sobre o fixture `Base` de `tests/test_selo_repositorio.py`, por script fora do repositório.

Achados anteriores:
- A4: corrigido no critério escrito (sha de 40 e sufixo `-parecer-` em hexa minúsculo). S4, S5 e S6 refeitas dão rc=1 com "diverge do Revisar-sha"; os dois legítimos (sem edição, e branch que anda sem edição) dão rc=0 e o corpo segue o head novo. A mesma família segue aberta noutras grafias do ponto da cópia: virou o A5.

## Achados
- A5 (bloqueante) bin/forge-check:12354 · `copia_fora_do_sha` só lê sha de 40 em hexa minúsculo antes da crase. Ref (`refs/heads/develop`), sha curto ou sha em maiúsculas no `worktree add` do corpo passam com rc=0, e o git cria a cópia nesse commit (S7, S8, S9).

## Sondas
- S7 · gerar --codigo-em A; no corpo, o Revisar-sha do `worktree add` trocado por `refs/heads/develop`; brief selar --sem-selar · espera: rc=1, diverge do Revisar-sha · obtido: rc=0, "campos derivados em dia", cópia criada da develop
- S8 · gerar --codigo-em A; sha do `worktree add` do corpo trocado pelo da develop em maiúsculas; brief selar --sem-selar · espera: rc=1 · obtido: rc=0, "campos derivados em dia" (o git resolve o sha em maiúsculas: `git rev-parse --verify` dá o commit)
- S9 · gerar --codigo-em A; sha do `worktree add` do corpo trocado pelos 12 primeiros do da develop; brief selar --sem-selar · espera: rc=1 · obtido: rc=0, "campos derivados em dia"

## Detalhe dos achados
**A5, gravidade baixa.** Mesmo agente e mesmo ganho do A4: quem escreve o brief antes do selo (o Jarvis, por erro de modelo ou instrução injetada) aponta a cópia do parecer para outro commit e o selo diz "em dia"; o revisor revisa a develop e grava `commit:` com o Revisar-sha. A grafia de S7 é a mais provável por erro: é a forma da linha da cópia do autor (`refs/heads/<base>`, `linha_da_copia_local`), que um modelo copia de outro brief. O docstring promete "outro valor reprova"; a regex só vê um formato. O mesmo vale para o sufixo (`:12355`): sufixo em maiúsculas ou de outro tamanho escapa.

Correção mínima (P): no brief de parecer (o único caminho que chama `copia_fora_do_sha`), capturar o último argumento de todo `worktree add` do corpo, em qualquer grafia (o token antes da crase de fecho), e reprovar se não for literalmente o Revisar-sha; no sufixo, capturar `-parecer-<papel>-` seguido de qualquer hexa (maiúsculo ou minúsculo, qualquer tamanho) e reprovar se não for literalmente `sha[:12]`. Testes: S7, S8 e S9 como casos, mais o sufixo em maiúsculas. Dono: autor do PR (dev do `forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não rodei a suíte, que rodou no CI (linha `ci:` acima). Aqui rodei só as sondas S4 a S9 e os dois legítimos. Ferramentas: leitura do código e git local; nenhuma varredura externa se aplica.

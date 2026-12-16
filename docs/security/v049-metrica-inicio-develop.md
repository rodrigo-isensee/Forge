---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: 4b487274ec5dda48431bddfea4d1614d65fbf2b0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049, E1.2596 (PR 1564, `forge-contador --inicio`)

## Gatilhos
Gatilhos: ferramenta de `bin/` que lê entrada não confiável (assunto, datas e pais de commit do git, nomes de tag).

## Achados
- A1 (recomendado) bin/forge-contador:133 · data do autor com fuso fora de ±24h (commit cru, `+2500`) derruba o --inicio com traceback e rc=1, sem `forge-contador:` nem rc=2; o t1 (linha 151) já trata. Capture o ValueError do t0 e saia `não medido (data ilegível)` ou Erro.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-contador:133` (`dt.datetime.fromisoformat(commits[-1][0])` sem `try`), contra `bin/forge-contador:150-153`, que trata o mesmo erro no t1. Sonda local (repositório descartável no scratchpad): commit gravado com `git hash-object -t commit --literally` e linha de autor `1700000000 +2500`; o git o mostra como `%aI` `2023-11-15T23:13:20+25:00`; mesclado com `Merge pull request #7 from o/feat`, `forge-contador --inicio --ref develop` sai com rc=1 e `ValueError: offset must be a timedelta strictly between ...` no stderr, sem stdout. Com `+9959` o resultado é o mesmo. Caminho de ataque: um contribuidor com PR mesclado na develop leva na branch um commit com o fuso malformado (o formato de quatro dígitos passa no git); dali em diante, toda chamada do `--inicio` cuja janela inclua esse merge falha, até a próxima marca. Ganho: só a negação da métrica, sem execução nem vazamento. Severidade: baixa. Correção mínima: `try/except ValueError` em volta da linha 133, devolvendo `(None, "data ilegível do t0")` (o item conta em `nao-medidos`), mais um teste com o commit cru. Esforço: P. Dono: autor do PR (`software-engineer`). Explorável só para negar a métrica; não é `não explorável:`, por isso volta ao autor junto com o A1 do review.

**O que está limpo** (pedido do brief):
- Sem execução de texto: o `git` roda em lista de argumentos, sem shell (`bin/forge-contador:35`); `pais` vem de `%P` (hexadecimal), `marca` de `tag --list v[0-9]*` (não começa com `-`) e a `--ref` que começa com `-` é recusada (linha 279). Nenhuma entrada vira opção do git nem comando.
- Sem caminho fora da raiz: o `--inicio` só lê o repositório de `--raiz` (escolha de quem chama) e o `changelog.d/` da REF via `ls-tree`; não lê o quadro nem grava arquivo.
- Saída sem dado sensível nem sequência ao terminal: o assunto do commit não é impresso; saem só o número do PR (dígitos da regex), `%aI` e `%cI` (formatados pelo git). Sonda: merge com `\x1b]0;t\x07` no assunto e `\x1b[31m` no commit da branch: stdout sem nenhum byte de controle. O erro do t1 sai com `repr`.
- Regex: `RAMO_FORA` e `DE_FORA` são lineares no tamanho do assunto (sem quantificador aninhado). O A1 do review (`release-` em qualquer ponto) tira um item da métrica; é integridade de medida, já bloqueante lá, sem caminho de segurança próprio.
- Nota de custo, sem achado: `bin/forge-contador:125` lê o log inteiro de `p1..p2` antes de comparar com `TETO_COMMITS`; `--max-count=51` bastaria. Só tempo local, em repositório que quem chama já confia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do PR no head d5e9bbdc (só pareceres depois do Revisar-sha), suíte 10/10, instalação, mutação e bateria (verificações longas) verdes; `bateria` e `bateria (pareceres)` esperam os pareceres. Sondas rodadas localmente com o arquivo do Revisar-sha. Ferramentas: gitleaks, Semgrep e zizmor ausentes no PATH (lacuna; o diff não toca workflow nem traz segredo, conferido na leitura).

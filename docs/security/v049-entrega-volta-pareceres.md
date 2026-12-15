---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-volta-pareceres
commit: 2f87f656d072078c75c24f5010230246335ed299
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1486, E1.2176, volta 1)

Escopo: só o delta 83b96c60..2f87f656 (`forge-check parecer delta`: no domínio `bin/forge-check` e `tests/test_forge_check_entrega.py`; fora dele o fragmento do changelog e os JSON de mutantes). A rodada anterior (head 084a6346) fica no git. CI do head 2f87f656 verde em todas as suítes, instalação e baterias, fora a espera do parecer e do rótulo.

## Gatilhos
Gatilhos: controle do Forge (conferência de entrega que isenta parecer de portão do escopo do autor)

## Estado dos achados anteriores
- A1 (bloqueante): fechado. `superado_na_pasta` (bin/forge-check:3751, chamada em bin/forge-check:3746) recusa o `commit:` X quando outra versão da pasta do tipo, com a mesma `branch:`, cita um sha40 de que X é ancestral próprio; `rev-list`, `grep` e `merge-base` que falham contam como superado (bin/forge-check:3769, teste em tests/test_forge_check_entrega.py:580). A S1 rodada de novo: `y.md` sai `fora do declarado`, entrega rc 1 (tests/test_forge_check_entrega.py:537).
- A2 (recomendado): fechado. O frontmatter sai do mesmo texto normalizado que vai ao selo (bin/forge-check:3729), e o frontmatter que o CR muda em relação ao bruto não ancora (bin/forge-check:3732). A S2 rodada de novo: guarda False pelo próprio frontmatter, sem depender do `veredito_trocado` (tests/test_forge_check_entrega.py:597 e :607).

## Formas que procurei para escapar (todas fechadas)
Sondas próprias, num arquivo fora do repositório, sobre a fixture `VoltaComPortaoRetomado`:
- S1 com o autor regravando também `x.md` com o texto aprovado de X2 (o reprovado de X3 some do head): guarda False para `x.md` e `y.md`; a entrega sai rc 1 com `parecer reprovado de qa escondido`.
- S1 com a cópia numa subpasta (`docs/qa/sub/y.md`) e com o `x.md` apagado antes da cópia: guarda False nas duas.
- S2 com LF antes do `---` de abertura, com CRLF no texto todo mais um CR solto no fechamento, com o separador U+0085 no lugar do LF e com CR no meio da linha do veredito: guarda False nas quatro (o normalizado e o bruto divergem no frontmatter, ou o bruto não abre frontmatter).
- O superado só lê versões da história da branch (`de..head`, `--full-history`) e do Base-sha: o autor não remove o reprovado do portão sem reescrever a história enviada (`R-VERIFY`). A versão cuja leitura falha é ignorada (bin/forge-check:3765), mas a versão que supera é a do portão, com o nome que ele dá: sem caminho para o autor, não é achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sem varredura de segredo nem de dependência: o delta é lógica de conferência e testes. Seguem como cartão, fora do delta, os dois itens da rodada anterior (o registro de publicação como única âncora, sem conferir o status no GitHub, e a pasta de controle gravável pelo Bash do sandbox).

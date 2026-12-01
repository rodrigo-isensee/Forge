---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-caixa-decisoes
commit: f083eaa62205d420246f093d4651afa9012580c3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1033, PR 1098, caixa única das decisões do dono)

- ci: f083eaa62205d420246f093d4651afa9012580c3 verde

Gatilhos: controle da fábrica (`bin/forge-check`), leitura de arquivos da raiz de pedidos (`docs/regras/R-SEGURANCA.md`).

Escopo: só o diff `origin/develop...f083eaa6` (6 arquivos): `bin/forge-check` (+ `raiz_dos_pedidos`, `:2656`; despacho de `decisoes --abertas`, `:12121`; argumento, `:11817`), a docstring de `bin/forge_dono.py`, o fragmento do changelog, as specs de mutante e `tests/test_forge_dono.py` (`CaixaDeDecisoes`). CI do head: o run `CI` 46634348830 concluiu `success` em `f083eaa6`; o único `fail` de `gh pr checks 1098` é a `catraca` que espera o rótulo do dono, não a suíte.

## Conferência pedida

1. **A leitura é segura.** O comando novo só chama `forge_dono.cmd_abertas` (`bin/forge_dono.py:618`), sem mudança nele: leitura com teto (`_ler_com_teto`, `:609`), arquivo por link pulado (`:628`), quadro só se arquivo regular e não link (`:635`), sem escrita e sem rede. A saída passa por `sem_controle` (`bin/forge-check:12123`): sonda com ESC no texto da pergunta não deixou o byte na saída. O `--raiz-pedidos` continua preso a `~/.forge-contrib` e à raiz pela checagem já existente (`bin/forge-check:12043-12051`, sobre o caminho resolvido): raiz fora e raiz por link para fora saíram com rc 2, sem ler.
2. **A pasta-link é recusada.** `docs/pedidos` por link e `docs` por link, apontando para fora com uma pergunta marcada: rc 1 e `abertas: erro: docs/pedidos ou docs é link simbólico; recusado`, sem o texto de fora (o `cmd_abertas`, `:625`, e o rc propagado em `bin/forge-check:12124`, guardado pelo mutante M3 e por `CaixaDeDecisoes.test_pasta_de_pedidos_por_link_sai_com_rc_1`). Um `.md` por link dentro da pasta é pulado.
3. **O PR só acrescenta.** A extração de `raiz_dos_pedidos` reproduz a expressão que o `status` tinha em linha (mesma precedência do `--raiz-pedidos` e da primeira raiz com `docs/pedidos`); M22 e M23 de `tests/mutantes/v0481-s1-status-3.json` só trocam o texto `de`/`para` para o novo lugar, com os mesmos testes e a mesma guarda. O ramo `--abertas` entra antes do despacho de `decisoes` e não altera os outros caminhos. Nenhuma guarda, teste ou invariante removida (`docs/regras/R-CONFORMIDADE.md`).

Testes rodados aqui: `tests.test_forge_dono.CaixaDeDecisoes` (3, OK). A suíte inteira vale pelo CI acima.

## Sondas

## Detalhe dos achados

Sem achado no delta. Fora dele, já conhecido (`docs/security/v048-decisao-busca.md`, A1, "o mesmo no `cmd_abertas`, em cartão à parte"): um FIFO local com nome `.md` em `docs/pedidos/` prende o `cmd_abertas`, porque o laço (`bin/forge_dono.py:627-631`) não confere arquivo regular antes do `open`. Sondado agora pelo comando novo: `decisoes --abertas` com o FIFO não voltou em 8 s. O `status` já tinha a mesma exposição antes deste PR. Caminho: só um processo local na sessão (o git não carrega FIFO); o ganho é travar a própria consulta, que é visível e se resolve matando o processo. Severidade baixa. Pela G1.2, fica fora do delta e vira cartão, sem bloquear este PR. Correção mínima: `if arq.is_symlink() or not arq.is_file(): continue` em `:628`. Esforço P. Dono: `developer` (autor de `forge_dono.py`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em pasta temporária e o teste novo. Sem varredura de segredos ou de dependências: o diff não toca configuração, dependências nem workflow.

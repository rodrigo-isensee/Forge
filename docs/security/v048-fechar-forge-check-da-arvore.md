---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 242a309aced64f8cadf15b820aac81fb0922352e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (FECHAR-USA-FORGE-CHECK-DA-ARVORE, volta 2, E14.154)

Volta por delta: 64aa8435..242a309a (merge 56583ec7 da develop c6edfe25 e o commit 242a309a). A volta 1 (reprovado só pelo CI, A5) fica no git. `forge-check parecer delta` lido, sem o que veio da base: no domínio, `bin/forge-testes` e `tests/test_fechar_check_da_arvore.py`.

- `bin/forge-testes:161`: o commit 242a309a só acrescenta `test_fechar_check_da_arvore` ao mapa `FORGE_CHECK`; `test_hooks_desarma_auto` (`:167` e `REAPROVEITAM_O_LOTE`) veio da develop pelo merge. Lista de seleção de testes, sem efeito em portão nem em `bin/forge-fechar`.
- `tests/test_fechar_check_da_arvore.py:82`, `:99`, `:120`: só docstrings com o texto literal de S1-S3; o corpo dos testes não mudou.
- Merge 56583ec7 sem resolução manual (`git show --cc` vazio); `bin/forge-fechar` não mudou no delta, então a releitura da volta 1 (`:246-252`, `:480-488`) segue valendo.

Gatilhos: controle do fluxo de merge (portão de pareceres do passo 1 do `forge-fechar`), escolha de executável por caminho em `bin/`.

- ci: 242a309aced64f8cadf15b820aac81fb0922352e verde (run 46207942398 `success`: suíte partes 1-5, bateria, instalação, catraca, teto de pulados)

## Estado dos achados anteriores
- A5 (bloqueante) corrigido: módulo no mapa (`bin/forge-testes:161`); `tests.test_testes_tocados` passa local e a suíte parte 1/5 do CI, onde falhava, passou no head.
- A1-A4 seguem corrigidos (código fora do delta). Os cartões C1 e C2 da volta 1 já são o cartão FECHAR-LINKS-DOS-AUXILIARES e não voltam.

## Verificações
- `python3 -m unittest tests.test_fechar_check_da_arvore tests.test_testes_tocados` no head: 215 testes OK (1 pulado, do `test_testes_tocados`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática; o delta não traz credencial, dependência nem workflow (`gitleaks` e `zizmor` não se aplicam).

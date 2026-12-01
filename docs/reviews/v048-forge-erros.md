---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: 459cebee5fd11acffbd5edf09f209a25a2b134c6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (forge-erros, P1 de erros-pela-ferramenta, PR 1075, revalidação da volta, E14.1041)

Delta lido: `forge-check parecer delta docs/reviews/v048-forge-erros.md`, intervalo `003a911d..459cebee`, sem o que veio da develop. O merge `c7b2d72c` entrou sem resolução manual (`git show --cc` vazio); `bin/forge-testes` e `docs/indice-forge.md` mudaram só pela develop, revisados nos próprios PRs. No domínio do item: `bin/forge_erros.py`, `tests/test_forge_erros.py`, `tests/mutantes/v048-forge-erros-2.json` (M15 reescrito) e `tests/mutantes/v048-forge-erros-8.json` (M50 a M53).

## Verificação
- ci: 459cebee5fd11acffbd5edf09f209a25a2b134c6 verde
- `gh pr checks 1075` no head 459cebee: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer.
- `python3 -m unittest tests.test_forge_erros`: 25 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-forge-erros-8.json --processos 1`: M50 a M53 morreram; na `-2.json`, M14, M15 e M16 morreram.
- `bin/forge-mutante --cobertura --base 003a911d`: rc 0; `bin/forge_erros.py:80` coberta por M15 e M50.
- Tamanho (H1): `bin/forge_erros.py` segue com 149 linhas; um comportamento.
- A f-string com aspas iguais aninhadas (`FORA_DO_NOME.sub("?", ...)`) exige Python 3.12, o mínimo do CI e da instalação.

## Revalidação dos achados
- A1 (bloqueante) resolvido: `LINHA_DA_RETRO` lê `[\w.-]+` antes do `@` e a chave nasce de `FORA_DO_NOME.sub("?", arq.stem)`, o mesmo conjunto; a sonda S1 virou `test_pedido_de_nome_acentuado_casa_com_a_retro` (M51), e o nome com caractere de controle sai com `?` na chave (M52).
- A2 (recomendado) resolvido: `erros_dos_pedidos` deduplica por chave (`test_anotacao_dupla_conta_uma_vez`, M53).
- A3 (recomendado) resolvido: a 1ª linha da docstring fecha a frase, e o índice a reproduz inteira.
- O fim da janela no futuro (A1 da segurança) é recusado com relógio injetável (`agora`), fixado nos testes (M50); o mérito fica com o parecer de segurança.

## Sondas
- S1 · pedido de teste de id acentuado (revisão) com um ERRO-JARVIS de 2026-11-10 10:00 e retro 1.0.0 com a chave `revisão@2026-11-10 10:00#e8863711` · espera: `falta_na_retro` = [] · obtido: [] (no head 459cebee, pelo teste que a reproduz)

## Parecer
Aprovado. As correções são pequenas, cada guarda nova tem teste do ramo de falha e mutante que morre, e a chave volta a ser lida pelo mesmo conjunto que a gera.

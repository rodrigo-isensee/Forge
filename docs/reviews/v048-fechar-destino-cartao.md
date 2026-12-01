---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-destino-cartao
commit: 2938e116ed272f022547e76bd611fe3cbed556b2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.894, PR 1080, 1ª rodada no head 2938e116)

Escopo lido: `git diff e83f6403...2938e116` (Base-sha do brief): `bin/forge-fechar`, `tests/test_fechar_move_cartao.py`, `tests/mutantes/v048-fechar-destino-cartao.json`, `tests/mutantes/v046-fechar-lote.json` (o mutante da guarda de Pronto segue a linha nova), `changelog.d/v048-fechar-destino-cartao.md`. Item (a) do cartão QUADRO-ATUALIZADO-PELO-MERGE (etapa E14.829).

## Verificação
- ci: 2938e116ed272f022547e76bd611fe3cbed556b2 verde
- Fonte do CI: `gh pr checks 1080`, run 46553651788 `completed success` no head 2938e116 (suíte 1/5 a 5/5, instalação, bateria passos e verificações longas, teto de pulados, árvore provada) e catraca (conferência) verde; pendente só `bateria (espera parecer)`, que espera os pareceres.
- Testes do diff, à mão: `python3 -m unittest tests.test_fechar_move_cartao` · 28 testes, OK.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-fechar-destino-cartao.json` · os 5 morreram (`bin/forge-fechar:150`, `:243`, `:1082` duas vezes, `:1083`); o mutante de `tests/mutantes/v046-fechar-lote.json` da guarda `bin/forge-fechar:1082` (cartão já em Pronto não grava) morreu.
- Cobertura: `bin/forge-mutante --cobertura --base e83f6403` · `não coberto: bin/forge-fechar` (shell não é analisado pela ferramenta); à mão, as guardas mudadas (linhas 150, 243, 1082 e 1083) têm um mutante cada.
- `shellcheck bin/forge-fechar` · sem achados.
- Tamanho (H1): 15 linhas adicionadas e 10 removidas em `bin/forge-fechar`, um comportamento; dentro do teto.

## Leitura (checklist)
1. Escopo: `--cartao-para` com lista fechada (`Pronto` ou `Aguardando sua validação`), recusa antes do passo 1, e o destino vale para o `--cartao` e para as linhas `Cartão:` do corpo. Cartão em Pronto não volta (o merge não regride o quadro). O item (b) fica com a E14.830, como o PR declara.
2. Regras: fragmento em `changelog.d/`, `CHANGELOG.md` e versão intocados; a coluna existe no `templates/projeto/KANBAN.md`.
3. Legibilidade: `para_q` escapa só os espaços, justificado no comentário (o `%q` daria `$'...'` no acento); a lista fechada torna isso suficiente.
7. Testes: 8 novos, por subprocesso com `forge-check` e `gh` falsos: movimento depois do merge (ordem conferida), corpo, já no destino, já em Pronto, falha com o comando impresso, valor fora da lista (incluindo vazio e caixa errada), sem valor e `--dry-run`. Ramos de falha das guardas com teste de comportamento.
9. Commits: `feat` e `test` coerentes.

## Achados
- A1 (recomendado) bin/forge-fechar:171 · `--cartao-para` passa calado em `--lote`, `--laco`, `--corte` e `--promover`, que recusam `--cartao` (sondado: `--lote a:melhoria/a b:melhoria/b --cartao-para Pronto` passa a checagem de modo). Somar `para_cartao != Pronto` às quatro recusas; vira cartão.

## Parecer
Aprovado. O destino novo é estreito (duas colunas), não regride cartão de Pronto, e cada guarda mudada tem mutante morto e teste do ramo de falha. A1 é consistência de uso, sem defeito no caminho do item; não bloqueia.

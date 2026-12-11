---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechamento-cita-abrir-pedido
commit: 675ddd48fa814efa3ccb5fda215ec63f93e9a882
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1254, PR 1373, cartão RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA, fatia do texto)

Classe T. Diff contra a base `ac420853`: `docs/fechamento-integrador.md` (+1 linha, a 111, 0 removidas) e `changelog.d/v049-fechamento-cita-abrir-pedido.md` (novo). Primeira rodada.

- ci: 675ddd48fa814efa3ccb5fda215ec63f93e9a882 verde

Run 48441380172, headSha igual ao `commit:`; todos os checks em `pass` ou `skipping` (jobs de push na develop), fora `bateria (espera parecer)`, que espera este parecer.

## Conferência
- Texto contra `abrir_pedido_da_marca` (`bin/forge-fechar:2036-2046`): caminho `<quadro>/docs/pedidos/release-<versão>.md`, comando `--versao <versão> --pedidos <pasta>`, `--dry-run` só imprime (`rodaria:`), saída 1 imprime `já existia`, outro código vira aviso em stderr com o comando. Bate.
- Gatilhos do V5 (`bin/forge-fechar:2093-2114`): chamado com o ramo da marca já no `origin` (leitura sem erro) e depois do PR em rascunho aberto. Bate com "com o PR da marca aberto, ou o ramo dela já no `origin`".
- `main` de `scripts/abrir-pedido-release.py:133-148`: 0 gravado, 1 já existe (nada gravado), 2 na `Recusa`. Bate; os motivos da saída 2 batem com `abrir()` (linhas 108-127), com a omissão do A1.
- CORTE-PELO-CONTADOR e CORTE-MARCA-PRONTA: linhas iguais byte a byte entre a base e o head (`diff` das linhas com os dois IDs: sem diferença).
- `tests/config.json`: fora do diff (`git diff --stat ac420853..HEAD -- tests/config.json` vazio).
- Ataques do lote no corpo do PR: presentes (3), com a conferência citada; critério de reversão e medida presentes.
- Commit único, Conventional Commits em português, um comportamento; fragmento no formato `### Alterado`.

## Achados
- A1 (recomendado) docs/fechamento-integrador.md:111 · a lista da saída 2 omite `--depende-de` fora da forma (scripts/abrir-pedido-release.py:119-120); vale citar a docstring do script em vez de enumerar, para não divergir quando ela mudar.
- A2 (recomendado) scripts/abrir-pedido-release.py:128-129 · erro de escrita depois do `os.open` (ex.: disco cheio) sai sem captura com código 1 do Python, e o forge-fechar imprime `já existia`; o texto diz que erro ao gravar sai 2. Código anterior ao diff: cartão.

## Sondas

## Parecer
Aprovado. Só acréscimo de documentação, fiel ao código em `bin/forge-fechar` e ao `main` do script; nada resumido nem trocado nos itens do `--corte`, `tests/config.json` intocado e CI do head verde. A1 e A2 são recomendados (R-REVIEW): viram cartão depois do merge; o A2 é defeito do script fora deste diff, que o texto apenas repete da docstring.

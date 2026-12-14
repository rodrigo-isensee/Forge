---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-autoria-registra-na-sessao
commit: c5ee551f6d464c901210823086d7d540848947eb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (PR 1443, E1.1816 e E1.1820, rodada 1, E1.1843)

- ci: c5ee551f6d464c901210823086d7d540848947eb verde

Contagem: 0 bloqueantes, 1 recomendado. Veredito: aprovado.

## Escopo
Primeira rodada (R-REVIEW), classe C (`hooks/conformidade.py`, `bin/forge-testes`). Diff 506a8c88..c5ee551f, 5 commits:
`clone_liberado` (+5/-2), registro do teste novo no `bin/forge-testes`, `tests/test_autoria_na_sessao.py` (12 testes),
spec nova `tests/mutantes/v049-autoria-na-sessao.json` (4 mutantes) e as specs `tests/mutantes/v049-e1819-3b.json` e
`-3b-2.json` alinhadas à linha nova (AR-12).
O head do PR 1443 foi conferido por `gh pr view 1443 --json headRefOid` e é c5ee551f, sem commit depois dele.

## Leitura
- `hooks/conformidade.py:4551-4555`: `comum.parent.parent == area` junto com `diretorio_comum(comum.parent) == comum` só
  aceita um comum que seja o `.git` em pasta, sem `commondir`, de um filho direto da área. Isso cobre o clone próprio
  (comum = `real/.git`) e a worktree dele. O `origin` lido do disco segue tendo de ser o da sessão. O repositório nu, o
  clone aninhado, o clone fora da área e o `.git` forjado (comum None, recusado antes de `comum.parent`) ficam de fora.
  A mudança amplia o conjunto aceito só para a worktree de um clone que já era aceito, e o PreToolUse "cópia de outro
  agente" e o M9.2 seguem valendo (testes de ataque 1 a 3).
- Guardas: as linhas 4551 e 4553 têm um mutante por condição, nas três specs acima. Cada uma tem teste do
  ramo de falha por comportamento (registro ausente), sem leitura da fonte. `forge-mutante --cobertura --base 506a8c88`
  deu as duas linhas "coberta · declarado, não provado". Tentei a execução dos mutantes duas vezes, e o semáforo recusou
  as duas por carga (load1/nproc 1.00, teto 0.75). Pela decisão do dono de 13/12 15:56, a prova é o CI.
- Tamanho (H1): 7 linhas de código em `hooks/conformidade.py` e 2 em `bin/forge-testes`, um comportamento só.
- Testes afetados rodados na cópia: `python3 -m unittest tests.test_autoria_na_sessao`, 12 testes, OK.
- Os itens do Entregar de E1.1816 e E1.1820 têm commit: conserto 10f11128, teste vermelho 1b7150d4, o sobrevivente morto por
  asserção (guarda `hooks/conformidade.py:4551`, área trocada) dd736845 e repositório nu c5ee551f.

## Achados
- A1 (recomendado) tests/test_autoria_na_sessao.py:75 · duas linhas em branco entre métodos da classe (E303); e o corpo do PR nomeia os mutantes por IDs diferentes dos da spec `tests/mutantes/v049-autoria-na-sessao.json`.

## Sondas

## Parecer
Aprovado. O conserto é mínimo e o critério de reversão está no PR. As guardas novas têm um mutante por condição e teste
do ramo de falha, e o CI do head está verde. O A1 é de forma e vira cartão depois do merge.

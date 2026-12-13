---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: 1bc1c782382ea0ad605c2ff0eff7c64d9f409baf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (PR 1417, PR-3b, rodada 4, E1.1709)

- ci: 1bc1c782382ea0ad605c2ff0eff7c64d9f409baf verde

## Escopo da rodada
Revalidação (H3, R-REVIEW). Li só o `forge-check parecer delta` deste arquivo, intervalo bed8a7b0..1bc1c782, domínio
"código e testes": `bin/forge-check`, `tests/test_autoria_clone.py` e `tests/mutantes/v049-e1819-3b-8.json`. O delta é a
volta 4 (E1.1701), resposta ao A1 do parecer bf5402d6 (e ao A3 da segurança no bed8a7b0). Head do PR 1417 conferido com
`gh pr view 1417 --json headRefOid`: 1bc1c782, sem commit depois dele.

## Delta lido
- `bin/forge-check:1566-1573`: `origin_do_forge` lê a âncora no `repository` do `.claude-plugin/plugin.json` do `PLUGIN`
  (a cópia que roda o `forge-check`, a vigente, fora da escrita do clone). Âncora ilegível (arquivo ausente, JSON inválido,
  sem `repository`, fora de `REMOTO`) ou `origin` do clone ilegível dá True: falha fechada, o publicar não lê registro.
  O `origin` igual à âncora dá True. A lista da área (`origin_do_disco`) só entra depois, como "ou" a mais: só acrescenta
  recusas, nunca as tira.
- A comparação é pela tupla (host, dono, repo) em minúsculas, a mesma do `repositorio_do_remoto`. Uma variante de host que o
  `gh` normaliza (ex.: `www.github.com`) escaparia da âncora, mas o `pr_aberto` recusa o PR cuja URL não bate com o
  `origin` (M18.1). Então não há caminho que publique por essa via.
- T1 (`area_sem_o_forge`): 9 subTests. S1/S2 no `.forge/wt` com `versao` e S3 fora da área, cada um nas três formas de
  área sem o Forge (origin OUTRO, área vazia, config ambígua). Mais a âncora ilegível, o `origin` do clone ilegível e a
  âncora de outro repositório com a área contendo o Forge (o "ou"). Todos esperam rc 1, "autoria: sem registro" e nenhum
  POST. A minha S1 da rodada 3 é o primeiro subTest. O `assertGreaterEqual(len(casos), 9)` cobre o mínimo da lista (item 11).
- Specs 3B-M61 a M64: um mutante por operando da guarda nova e um para a guarda inteira (lista da área como fonte única).

## D-4 (o afrouxamento não passa do aprovado)
O "é o Forge" agora depende de uma âncora fixa e falha fechado. Um clone do Forge fora da área do Forge é recusado em
qualquer estado da área (vazia, varrida ou com config editada). O único que passa a aceitar registro de `<x>/.forge/run`
é o clone de outro repositório num `.forge/wt` com `versao`, ou seja, a cópia da área liberada do próprio projeto. Isso
fica dentro da D-4, e o A1 do bf5402d6 está fechado. O fechamento do A3 da segurança é dela (R-SEGURANCA): cito, sem
refazer.

## Teto (H1)
A ferramenta mede `git diff --numstat --no-renames c47babc8...1bc1c782`: `bin/forge-check` 67+6, `bin/forge-testes` 2+2 e
`hooks/conformidade.py` 87+7, ou seja, 171 linhas, como diz a linha `teto:` do corpo. A linha agora traz o motivo que
decide: o N7 no estado intermediário do corte e o import de `origin_do_disco` na ordem inversa, medidos na rodada 3. Os 8
a mais são a âncora. O excesso continua sustentado.

## Verificadores
- CI do head: runs 49055004508 (CI) e 49055052080 (Catraca), em 1bc1c782, concluídos com sucesso: as 10 partes da
  suíte, as baterias, a instalação e `catraca (conferência)`. Ficam de fora só `bateria (espera parecer)` e `catraca`
  (espera o rótulo do dono). Não rerrodei a suíte inteira.
- Suíte do item no 1bc1c782: `python3 -m unittest tests.test_autoria_clone`, 30 testes OK.
- Mutantes 3B-M61 a M64, aplicados um a um numa cópia do head contra o teste da spec: os 4 morreram. O autor declara a
  rodada oficial das specs `3b-7` e `3b-8` com rc 0 e `--cobertura --base c47babc8` com rc 0.

## Parecer
Aprovado no 1bc1c782. A âncora fixa no manifesto do plugin em execução, com falha fechada, tira a decisão do estado
mutável da área. A lista da área fica só como recusa a mais. A S1 da rodada 3 virou subTest, cada operando novo tem
mutante morto e a linha `teto:` traz o motivo real.

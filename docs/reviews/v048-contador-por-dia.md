---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-contador-por-dia
commit: c7a0e7140ca0140be0f87defe1c21e0756c974ba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.267, PR 999, 1ª rodada, head c7a0e714)

## Escopo lido
Diff `62d6f42f..c7a0e714`: `bin/forge-contador` (+39/-3), `tests/test_forge_contador.py` (classe `RitmoPorDia`, 10 testes), `tests/mutantes/v048-contador-por-dia.json` (M1–M8), `tests/mutantes/v048-contador-por-dia-2.json` (M9–M11), `changelog.d/v048-contador-por-dia.md`.

## Verificação
- ci: c7a0e7140ca0140be0f87defe1c21e0756c974ba verde
- `gh pr checks 999` no head: todos `pass` ou `skipping`, nenhum pendente nem reprovado (run 46244997148).
- suíte: c7a0e7140ca0140be0f87defe1c21e0756c974ba rc=0 módulos=test_forge_contador
- testes do item: `python3 -m unittest tests.test_forge_contador` → 45 testes OK; `RitmoPorDia` 10/10 OK.
- mutantes: `bin/forge-mutante --processos 1` nas duas specs → M1–M11 morreram.
- cobertura das guardas: `bin/forge-mutante --cobertura --base 62d6f42f` → toda linha de guarda do diff coberta por um mutante declarado.
- `docs/engineering/praticas.md`: nenhuma regra "decidida por: leitura" alcança o diff.

## Leitura
- Um comportamento só, ~39 linhas de código, dentro do teto H1.
- O `--por-dia` sai antes de `teto()` e da linha de versão, e `entregues()` só testa se `PR.search` acha algo. Os grupos de captura novos não mudam o contador de N de 20.
- O dia vem de `%cI` com `.astimezone()`, no fuso da máquina, como a diretriz 32 pede. `test_dia_pelo_fuso_da_maquina` fixa `TZ=UTC`, então o teste é determinístico.
- Os commits do `--first-parent` não estão em ordem de data. Por isso o corte do `--desde` usa `continue`, e não `break`, o que está certo.
- `--desde` ilegível, `--desde` no futuro e `--desde` sem `--por-dia` saem com 2 pelo `p.error`. Data ilegível no log vira `Erro` com o sha. O git falso do teste só troca o subcomando exato `log` (posição `$3`), com a mesma regra do script (checklist 12).

## Achados
- A1 (recomendado) tests/test_forge_contador.py:375 · `RitmoPorDia` vem depois do `if __name__ == "__main__": unittest.main()`. Rodar o arquivo direto dá 35 testes, contra 45 pelo módulo, e pula os 10 novos. O CI roda pelo módulo e os cobre. Mova a classe para antes do bloco.

## Parecer
Aprovado. O item faz o que a E14.250 pede, sem nada a mais. Toda guarda do diff tem teste do ramo de falha e um mutante que morre, e o CI do head está verde. O A1 vira cartão depois do merge.

O parecer de segurança (`docs/security/v048-contador-por-dia.md`, A1 `--ref` cru no `git log`, A2 controles no `fora:`) está reprovado. É dela (R-SEGURANCA), e eu o cito sem refazer. A correção volta ao autor antes do merge, e este parecer é revalidado pelo delta.

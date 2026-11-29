---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-contador-por-dia
commit: 66a1c733892bfbd72d4650300d63fd99fea1191e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.267 e E14.286, PR 999, revalidado no head 66a1c733)

## Escopo lido (1ª rodada, head c7a0e714)
Diff `62d6f42f..c7a0e714`: `bin/forge-contador` (+39/-3), `tests/test_forge_contador.py` (classe `RitmoPorDia`, 10 testes), `tests/mutantes/v048-contador-por-dia.json` (M1–M8), `tests/mutantes/v048-contador-por-dia-2.json` (M9–M11), `changelog.d/v048-contador-por-dia.md`.

## Verificação (1ª rodada)
- `gh pr checks 999` no head c7a0e714: todos `pass` ou `skipping`, nenhum pendente nem reprovado (run 46244997148).
- suíte: c7a0e7140ca0140be0f87defe1c21e0756c974ba rc=0 módulos=test_forge_contador
- testes do item: `python3 -m unittest tests.test_forge_contador` → 45 testes OK; `RitmoPorDia` 10/10 OK.
- mutantes: `bin/forge-mutante --processos 1` nas duas specs → M1–M11 morreram.
- cobertura das guardas: `bin/forge-mutante --cobertura --base 62d6f42f` → toda linha de guarda do diff coberta por um mutante declarado.
- `docs/engineering/praticas.md`: nenhuma regra "decidida por: leitura" alcança o diff.

## Leitura (1ª rodada)
- Um comportamento só, ~39 linhas de código, dentro do teto H1.
- O `--por-dia` sai antes de `teto()` e da linha de versão, e `entregues()` só testa se `PR.search` acha algo. Os grupos de captura novos não mudam o contador de N de 20.
- O dia vem de `%cI` com `.astimezone()`, no fuso da máquina, como a diretriz 32 pede. `test_dia_pelo_fuso_da_maquina` fixa `TZ=UTC`, então o teste é determinístico.
- Os commits do `--first-parent` não estão em ordem de data. Por isso o corte do `--desde` usa `continue`, e não `break`, o que está certo.
- `--desde` ilegível, `--desde` no futuro e `--desde` sem `--por-dia` saem com 2 pelo `p.error`. Data ilegível no log vira `Erro` com o sha. O git falso do teste só troca o subcomando exato `log` (posição `$3`), com a mesma regra do script (checklist 12).
- Na 1ª rodada, o A1 (recomendado) apontou que `RitmoPorDia` vinha depois do `if __name__ == "__main__"` e que rodar o arquivo direto pulava os 10 testes novos. A volta 1 resolveu isso, e o achado saiu do bloco.

## Revalidação no head 66a1c733 (E14.286, delta lido)
- delta lido: `forge-check parecer delta` deu o intervalo `c7a0e714..66a1c733`, com estes arquivos no domínio: `bin/forge-contador`, `tests/mutantes/v048-contador-por-dia-2.json` e `tests/test_forge_contador.py`. O resto já tinha sido lido na 1ª rodada. Critério: o mesmo da 1ª rodada, sem `critério mudou:`.
- ci: 66a1c733892bfbd72d4650300d63fd99fea1191e verde
- `gh pr checks 999` no head 66a1c733: todos `pass` ou `skipping`, nenhum pendente nem reprovado.
- testes do item: `python3 -m unittest tests.test_forge_contador` → 47 OK. Rodar o arquivo direto (`python3 tests/test_forge_contador.py`) também dá 47, então o A1 está fechado.
- mutantes: `bin/forge-mutante --processos 1 --ids M9,M12,M13,M14` → os quatro morreram (M9 na linha 97, M12 na 187, M13 na 18, M14 na 99).
- cobertura: `bin/forge-mutante --cobertura --base c7a0e714` → a guarda nova `bin/forge-contador:187` está coberta por M12.
- `--ref` com traço: a guarda fica em `main`, antes de qualquer chamada ao git, e vale para os dois caminhos (o contador de N de 20 e o `--por-dia`). Ela sai com 2 pelo `p.error`. `test_ref_que_comeca_com_traco_e_recusada` transforma em teste a sonda S1 da segurança e confere que o arquivo do `--output` não foi criado.
- `git()` em bytes: os outros chamadores (`ls-remote` e `tag` com `splitlines`/`split`, `show` com `json.loads`, `ls-tree -z`) dão o mesmo resultado sem a tradução de fim de linha do modo texto. O `entregues()` não muda: o `splitlines` já quebrava no CR antes, quando o modo texto o trocava por LF. O `-z` vale só para o `por_dia`, então a contagem de N de 20 continua a mesma, como o brief afirma.
- `visivel` só se aplica ao `fora:`. As linhas `dia:` levam só os dígitos do grupo do `PR`, e o erro de data cita só o sha. `test_controle_no_assunto_sai_escapado_em_fora` afirma o stdout inteiro, com ESC, CR, BEL, DEL e C1 escapados, e prova que o CR não forja uma linha `dia:`. O teste do fuso também passou a afirmar o stdout inteiro e o código de saída.
- M9 foi realinhado com o `-z`. M13 tira 0x0d–0x1f da classe e morre pelo `\x0d`/`\x1b` esperados. M14 troca CR por LF antes do split e morre pelo `\x0d` esperado.

## Parecer
Aprovado no head 66a1c733. A volta 1 fecha o A1 deste review e faz as correções pedidas pelo parecer de segurança (A1 `--ref`, A2 controles em `fora:`). Cada guarda nova tem teste do ramo de falha e um mutante que morre, e o CI do head está verde. O código continua dentro do teto H1. Nenhum bloqueante novo apareceu no delta. A revalidação do parecer de segurança é dela (R-SEGURANCA): eu a cito sem refazer.

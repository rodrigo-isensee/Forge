---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fixtures-libera-velhas
commit: 80190aeee31b5eb144144b6e4eaf14c81dac133a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.809 (1ª rodada do PR 1067, fixtures libera velhas)

Diff lido: `git diff ed37f103...80190aee` (4 fixtures `*-libera.json` em `tests/hooks_velhas/mp1311-conformidade-destino/conformidade/`, `tests/test_fixtures_libera_velhas.py`, `bin/forge-testes`, `docs/engineering/v048-fixtures-libera-velhas.md`, `docs/qa/fixtures-libera-velhas.md`, fragmento do changelog) e os dois commits da branch (`f5167e93`, `b90fe5db`).

## Gatilhos
Gatilhos: teste do hook `conformidade` (fixtures que fixam o que o hook libera), lista do executor de teste em `bin/forge-testes`.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que o brief pedia:

- **Nenhuma fixture apagada protegia caso explorável.** As 12 remoções de `b90fe5db` são 11 fixtures `*-libera.json` e a spec de mutante `tests/mutantes/v048-fixtures-libera-velhas.json`, todas criadas na própria branch (`f5167e93`) e nunca presentes na develop: o diff líquido contra `ed37f103` só adiciona. Fixture `libera` afirma que o hook deixa passar; apagá-la não afrouxa guarda nenhuma, só deixa de exigir que o hook libere. As 11 barravam na develop (trava-modelo: escrita em `.githooks/` e `.forge/config.json` na raiz da sessão; mp1311: `$TMPDIR`/`${` com ação crítica e leitura que cita a prova da suíte, R-VERIFY); continuam barrando, que é o lado seguro. Nenhum arquivo de `hooks/`, `.githooks/` nem `tests/hooks/` mudou.
- **As 4 que ficam não fixam liberação perigosa** (`tests/test_fixtures_libera_velhas.py:17` a `:24`): commit em heredoc e `git push origin feature/x` da branch de trabalho, heredoc com apóstrofo, o laço de leitura `gh pr view`/`gh pr checks` com cache no `$TMPDIR`, e `sed -i` em `src/app.js` com restauração. Nenhuma escreve em arquivo protegido, envia para `develop`/`homolog`/`main`, usa `--no-verify`/`--force` nem toca `docs/security/` ou a prova da suíte (R-CONFORMIDADE, R-MAIN, R-VERIFY preservadas). Se o hook endurecer contra uma delas, o teste cai e a decisão volta ao dono, sem caminho silencioso.
- **Execução isolada:** o módulo roda as fixtures pela máquina de `tests/test_hooks.py` com `guarda_git` (`tests/test_fixtures_libera_velhas.py:14`), em pasta temporária; `bin/forge-testes:173` e `:179` só incluem o nome no conjunto do forge-check e no lote do `test_hooks`, sem nome vindo de entrada.
- Teste novo rodado localmente: `python3 -m unittest tests.test_fixtures_libera_velhas`, 1 teste, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. CI do `80190aee` (`gh pr checks 1067`): suíte 3.12 (partes 1 a 5), instalação 3.14, teto de pulados, catraca e árvore provada verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres. Ferramentas: leitura do diff e dos commits, o teste novo, check-runs do head. Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).

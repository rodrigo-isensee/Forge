---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pq-variavel-toda-cerca
commit: bf6f21888e0c707794d96435da92103e2a77176c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1462, guarda de variável em toda cerca, E1.2021; review E1.2026)

1.ª rodada, lista completa. Diff `abe1253d..bf6f2188`: `tests/test_pq_sem_variavel_skills.py` (+34/-3), `tests/mutantes/v049-pq-variavel-toda-cerca.json` (novo, 3 mutantes) e o fragmento `changelog.d/v049-pq-variavel-toda-cerca.md`. Sem código de produção; o teto H1 não se aplica.

## Achados
- A1 (bloqueante) tests/test_pq_sem_variavel_skills.py:37 · cerca com info string além de \w (`text exemplo`, `shell-session`, recuo, 4 crases) não casa a regex; o fechamento dela vira abertura e o bloco bash seguinte vira prosa. Regressão: a base acusa (1), o head não (S1). Casar `^```(\S*).*$` e subteste.

## Sondas
- S1 · skill copiada + novo.md com "```text exemplo / saida / ```" e depois "```bash / <envio> > $TMPDIR/x / ```", recusas() · espera: novo.md acusado (base abe1253d: 1 recusa) · obtido: [] no head bf6f2188

## Parecer
**Reprovado** por A1. O resto do item está certo e fica registrado para a volta não reabrir:

- **Parse por abertura e fechamento:** troca correta da `BLOCO` não gulosa, e o contraexemplo `json` seguido de cerca sem linguagem no `test_d` prova que o fechamento do `json` não abre cerca nova. O defeito de A1 é só a regex da linha de cerca (`(\w*)\n?$`): toda abertura válida em CommonMark que não casa desalinha o pareamento do arquivo inteiro dali em diante. Correção: aceitar a info string inteira na linha de cerca e decidir pela primeira palavra (`lingua = info.split()[0] if info.strip() else ""`), com um subteste do caso da S1. Recuo de até 3 espaços e cerca de 4 crases podem ficar fora, mas então com a abertura não reconhecida tratada de forma que não desalinhe (ou um `assert` que acuse a cerca não pareada).
- **Spec fora da lista do brief:** aceita. É exigida pela catraca para guarda mudada (`R-REVIEW`, mutantes declarados); `"pedido"` com o slug da branch segue o uso das outras specs `v049-*`; `forge-mutante --conferir --base abe1253d`: "o trecho de cada spec do diff está no lugar"; `--cobertura --base abe1253d` sem pendência.
- **Mutantes M1 a M3:** o `forge-mutante` da fila recusou por carga (load1/nproc 1.00 no teto 0.75); apliquei cada um à mão numa cópia do head e rodei o teste declarado (`test_a`): M1, M2 e M3 `FAILED (failures=1)`, os três mortos. Eles mutam a skill, não a guarda; provam que a guarda nova acusa as três formas, não que a antiga falharia.
- **A prova do vermelho basta?** Sim, como prova manual, e eu a reproduzi: com a lista de linguagens voltada a `("bash",)` numa cópia do head, `test_d` dá `FAILED (failures=4)` (marcas `""`, `sh`, `shell`, `console`). É a mesma mutação que o mutante impossível (o `forge-mutante` não muta arquivo de teste) faria. Não exijo mais prova para o vermelho; exijo, na volta, o subteste de A1 com o mesmo tipo de prova (vermelho com a regex atual).
- **Suíte do item:** `python3 -m unittest tests.test_pq_sem_variavel_skills` no head: `Ran 4 tests`, `OK`.
- **CI do head:** no momento do parecer, `gh pr checks 1462` com `suíte (python 3.12, parte 6/10)` e `parte 8/10` ainda pendentes e o resto verde; sem CI verde não haveria aprovação de qualquer modo.
- **Recomendações sem achado:** a spec termina sem quebra de linha final; `test_d` está antes de `test_c` no arquivo. Cosméticos, sem cartão.

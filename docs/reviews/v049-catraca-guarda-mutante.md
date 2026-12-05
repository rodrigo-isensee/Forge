---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-guarda-mutante
commit: cbd9a88b1d131c98f733192c1a974dc45d1c5898
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1259, catraca cobra mutante da guarda do protegido em tests/, E1.585)

Cartão CATRACA-NAO-COBRA-MUTANTE-NEM-RAMO-DE-FALHA (E1.567). Diff `d2dd4dd2..cbd9a88b`, commit único: `tests/catraca.py` (+4/-3), `tests/test_catraca.py` (+14), `tests/mutantes/v049-catraca-guarda-mutante.json` (+9) e `changelog.d/v049-catraca-guarda-mutante.md` (+2).

## CI
- ci: cbd9a88b1d131c98f733192c1a974dc45d1c5898 verde
`gh pr checks 1259`: todos os checks do head verdes (suíte 1/10 a 10/10, bateria, instalação, teto de pulados, catraca (conferência)), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam os pareceres e o rótulo do dono. Suíte não rerrodada.

## Desenho contra o cartão
- A medida do cartão é "PR com guarda sem mutante declarado reprova na catraca (caso dos PRs 1129 e 1217)". O PR fecha a lacuna Python que restava: `guardas_do_diff` (tests/catraca.py:1147) passa a manter o arquivo PROTEGIDO mesmo quando casa com o `TESTE` do forge-check. Fora de tests/, nenhum PROTEGIDO casa com o `TESTE` (`git ls-files .githooks .github` sem pasta de teste), então o efeito fica só em `tests/catraca.py` e `tests/neutralidade.py`. O casamento por prefixo só aperta a regra, e `e_python` filtra o `tests/catraca.py.old`.
- PR 1129: o autor diz que o caso já reprova desde o E1.223. Não reproduzi; o achado não depende disso. PR 1217 (shell) foi para o cartão MUTANTE-COBERTURA-SO-LE-PYTHON, que existe no quadro. A parte "ramo de falha sem teste" do título do cartão não entra neste diff (A1).
- Um comportamento só. Tamanho (H1): 1 linha de código (a condição); o resto do +4/-3 é comentário e docstring. Bem abaixo de 150.
- Guardas: uma linha de guarda mudada (tests/catraca.py:1147), com um mutante declarado (GM-M1, `a.startswith(PROTEGIDOS)` para `a.startswith(())`). O mutante devolve exatamente o comportamento da base, e o teste declarado o mata (próximo item). Mutante não rodado aqui; a mutação é do CI.
- Teste que cai sem o conserto: com o `tests/catraca.py` da base d2dd4dd2 numa cópia descartável, `test_guarda_do_protegido_em_tests_entra_na_regra` falha (só aparece o `R-CONFORMIDADE: mudança em tests/catraca.py`, sem o R-QA). No head, passa. O teste cobre o ramo de falha (barra) e o ramo que passa (spec com M1 e M2), com teste de comportamento, não de texto da fonte.
- Fragmento de changelog presente, `### Corrigido`, sem edição do `CHANGELOG.md`. Commit em Conventional Commits em português.
- Corpo do PR: traz `## Ataques à mudança e o teste de cada um` com 6 ataques, cada um com o teste ou o motivo. Desvio declarado pelo autor: os ataques foram escritos depois do código, contra a ordem de 03/12. Compensei reproduzindo o teste vermelho na base, como dito acima; o ataque 3 (teste comum segue fora) usa um teste que já existia e segue verde.

## Testes rodados
`python3 -m unittest tests.test_catraca.GuardasDosHooks`: 16 testes OK no head. O teste novo na cópia com a catraca da base: FAILED (failures=1), como esperado.

## Achados
- A1 (recomendado) tests/catraca.py:1147 · O cartão pede também o ramo de falha sem teste e o caso do PR 1217 (shell); o PR cobre só a lacuna Python. Ao fechar o cartão, registre as duas partes restantes no MUTANTE-COBERTURA-SO-LE-PYTHON ou num cartão novo, para a medida não sumir.

## Sondas

## Parecer
Aprovado. O conserto é mínimo e certo: o código de controle protegido em tests/ entra na regra das guardas, o teste novo cai sem o conserto e mata o GM-M1, e o CI do head está verde. O A1 não bloqueia: vira cartão depois do merge.

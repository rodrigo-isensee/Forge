---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-volta-exige-publicacao
commit: 8ee658d17c4881986130145e7abb7da456bf0e47
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2338, PR 1512, a catraca volta a exigir a publicação da dona do parecer que aprova, head 8ee658d1)

Gatilhos: controle do CI (modo pareceres de `tests/catraca.py`, arquivo protegido), fronteira espera × defeito do portão de pareceres, JSON das publicações do PR como entrada não confiável.

## Resumo
Intervalo `265e408f...8ee658d1` (7 arquivos). O diff de `tests/catraca.py`, `tests/test_catraca.py`, `tests/test_catraca_autoria.py` e das três specs de `tests/mutantes/` é idêntico, linha a linha, ao inverso do revert `21301291` (o PR 1432, aprovado pela segurança no `a685bd4b`); o que muda é o contexto: o registro de autoria (PR 1443) já está na main. Relidos o diff inteiro, `conferir_publicacao` e, para a fronteira, os passos de publicações e de pareceres de `.github/workflows/ci.yml:674-746` (sem mudança neste PR).

Os quatro ataques do brief, ponta a ponta (repositório git temporário e JSON):
- Parecer forjado (aprovado escrito na árvore por quem faz push): sem status da dona é `falta`, espera e nunca verde (`tests/catraca.py:2569`); status de outro texto, de outro PR, noutro commit ou no contexto errado é defeito ou espera, nunca `vale` (`:2473`, `:2479`, `:2484`, `:2486`). Testes `test_a1_*`, `test_a2_*`, `test_a3_*`; o defeito vence a espera (`:2587`, `test_a1_defeito_domina_a_espera`).
- Publicação por outra conta: o filtro pela conta da dona vem antes de escolher o status mais novo (`:2472`); a dona vem do `BASE_REPO` (`:2405`, `:2729`), nunca do `HEAD_REPO`, e o fork é recusado antes. Testes `test_a5_*` (inclusive `test_a5_fork_com_a_conta_do_fork_reprova`) e `test_a4_autor_do_commit_nao_prova_autoria`.
- Comentário editado ou apagado: sha256 do corpo do comentário, da descrição do status e do arquivo têm de bater (`:2484`), e o comentário tem de ser da dona (`:2482`). Testes `test_a6_*`.
- Aprovação sem publicação: só o último parecer que aprova entra na conferência (`:2447`); sem `--publicacoes`, arquivo ilegível ou PR fora da forma é rc 1 (`:2545`, falha fechada), nunca espera. Testes `test_a8_*`, `test_sem_a_opcao_com_parecer_que_aprova_reprova`, `test_numero_do_pr_fora_da_forma_reprova`; `failure` mais novo derruba o aprovado antigo (`test_a7_*`).

Transição: o passo pareceres roda o script da base e só passa `--publicacoes` quando o `--help` dela o declara (`ci.yml:739`), então este PR não se trava; a exigência vale do primeiro PR depois do merge. O script segue sem token (`env -u TOKEN_DE_LEITURA`).

- ci: 8ee658d17c4881986130145e7abb7da456bf0e47 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática; `python3 -m unittest tests.test_catraca_autoria` aqui, 54 testes OK; comparação do diff com o inverso do revert `21301291` (idêntico). CI do Revisar-sha pelos runs 49553167499 (CI) e 49553167393 (Catraca), `completed success`, com os três jobs de mutação das specs do diff verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Lacuna: gitleaks, zizmor e actionlint fora do PATH, não instalados (`R-CUSTO`); o diff não traz segredo.

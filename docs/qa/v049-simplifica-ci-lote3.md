---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-ci-lote3
commit: 0c7acb32f5908126342c9d56ef5032a641bdd094
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (simplifica-ci-lote3, PR 1618, E1.3087)

- ci: 0c7acb32f5908126342c9d56ef5032a641bdd094 verde
`gh pr checks 1618` no head e602c20a (só o parecer de review sobre o 0c7acb32): suíte 10/10, instalação, mutação, catraca (conferência) e bateria (passos, verificações longas) pass; só `bateria (espera parecer)` pendente. Os runs do 0c7acb32 também terminaram em success.

## Achados

## Critério → teste → resultado
Critérios do item E1.3074 (docs/pedidos/v049.md, linha 143) e da volta E1.3081.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: R-REVIEW diz que "segue sozinho" não dispensa o rótulo `afrouxa-regra`, sem tirar nem somar exigência | CT-01 leitura do diff frase a frase de `docs/regras/R-REVIEW.md` | frases protegidas (instância autora, `critério mudou:`) | passou: a frase nova só repete o que R-LIMITES já exige |
| CA-2: ci-cd ganha "Falha de CI" pelas anotações do check-run | CT-02 leitura do diff de `skills/ci-cd/SKILL.md` | só leitura, sem custo (R-CUSTO) | passou |
| CA-3: a troca de "Simulação de merge" por ponteiro não perde conteúdo | CT-03 confronto com `skills/qa-testing/comandos.md` linhas 44-51 | os 3 passos e o aviso do rc 0 sem refs remotas | passou: tudo presente na fonte |
| CA-4: invariantes seguem verdes | CT-04 regex de `invariantes` de `tests/config.json` contra os dois arquivos (R-REVIEW 10 de 10, ci-cd 5 de 5) | frases protegidas | passou |
| CA-5 (E1.3081): frase `exige a marca ... critério mudou:` devolvida | CT-05 `tests.test_forge.BloqueanteSoComDefeitoProvado` e `tests.test_achado_teto_doc` | teto de caracteres sem tirar texto protegido | passou, 17 testes OK, rodados à mão |
| CA-6: até 40 linhas e fragmento do changelog | CT-06 `git diff --numstat`: 10 linhas a mais, fragmento presente | teto | passou |

## Cenários e resultado real
- O diff só muda texto (3 arquivos): sem código, sem guarda, sem mutante a declarar e sem teste novo; vermelho antes do verde não se aplica.
- Há afrouxamento real? Não. R-REVIEW fica igual ou mais claro; a única exigência nova é explicitação de regra existente.
- Suíte inteira não rodada à mão (PARECER-LE-O-CI): lida do CI. Carga: cgroup sem `cpu.pressure` (PSI desligado); só os 17 testes citados rodaram à mão, em segundos, sem janela de carga relevante.

---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: a8be3edfd58d98d2c70436b8aff456b076b0a958
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: v049-mutacao-no-ci (PR 1447, E1.1936), revalidação

Revalidação só do delta `27c9c9ef..a8be3edf` no domínio de devops (`.github/workflows/ci.yml` e `bin/forge-check`); o parecer anterior (reprovado por A1) segue valendo no resto. O head do PR é 42430017, que só soma o parecer do tech-lead sobre a8be3edf (`forge-check parecer delta`: nenhum arquivo do domínio mudou de a8be3edf a 42430017).

- ci: a8be3edfd58d98d2c70436b8aff456b076b0a958 verde (run 49180869988): `mutação (lista das specs)` e `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em pass; só `bateria (espera parecer)` pendente, que espera este parecer.
- contagem: 0 bloqueante, 0 recomendado

## Delta
- A1 resolvido. `JOBS_DO_AGREGADOR` exige `CI/mutação (specs do diff) (*)`; `checks_ruins` (bin/forge-check:1811) aceita o nome exato ou o prefixo `base + " ("` e continua exigindo `pass` em todas as pernas da família (`any(bucket != pass)` reprova a que falhou). Sem perna, fica "exigido, ausente": cancelado ou pulado não passa. Não afrouxa. Nomes de suíte e demais jobs seguem por igualdade exata.
- ci.yml: só o comentário do job `mutacao` mudou (agora diz a verdade sobre o sufixo da matriz); nenhum passo, permissão, ação, `if:` ou `needs` mexido. Sem `continue-on-error`, `|| true` nem `[skip ci]` (R-VERIFY); sem custo novo (R-CUSTO).
- Os testes pedidos no A1 existem: o fake de `test_forge_pronto` e o de `test_selo_e_entrega` trazem o nome vivo com o sufixo da matriz, e o teste de ausência cita `CI/mutação (specs do diff) (*) (exigido, ausente)`; o teste de needs distingue job de matriz. Fora do domínio de devops; lidos só pelo vínculo com A1, e o CI deles está verde.
- Mutantes e a spec de mutantes: fora do domínio, não relidos.

## Parecer
Aprovado: o único achado foi corrigido sem afrouxar o agregador. Mudança de `.github/` (só comentário): o push de workflow, se a catraca pedir, é do dono; avisar o `tech-lead`.

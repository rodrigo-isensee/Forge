---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-suite-em-partes
commit: e64c7ae7511a9054b26b36d9f4be5004f1c1942e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1684, suíte da release em 10 partes)

- ci: e64c7ae7511a9054b26b36d9f4be5004f1c1942e verde

Etapa E1.3486. Lido: `bdc2e194..e64c7ae7`, em `.github/workflows/release.yml`, nos três testes alterados, no teste novo, nas duas specs de mutação e no fragmento; mais `scripts/suite-partes.py` e `scripts/arvore-testada.py`, que não mudam.

**Afrouxamento real: não.** O rótulo `afrouxa-regra` é só de forma: `.github/workflows/` é caminho protegido pela catraca. A release continua exigindo a prova da árvore ou a suíte inteira verde com o teto de pulados, e o passo "Tag e release" é idêntico ao da base.

## Gatilhos
Gatilhos: CI/CD (`.github/workflows/release.yml`).

## Ataques do brief

| Ataque | Resultado | Evidência |
|---|---|---|
| Publicar sem suíte verde | não publica: das 625 combinações de resultado e prova rodadas no agregador, passam só a prova com partes e teto pulados, e partes e teto em success | `release.yml:149-154`; tabela rodada localmente |
| `always()` no agregador | seguro: só faz o job rodar para reprovar; árvore em falha, cancelada ou pulada sai 1 | `release.yml:136`, `:149` |
| `!cancelled()` na publicação | seguro: vem junto da igualdade com `success` do agregador, a única dependência direta; run cancelado antes dela não publica | `release.yml:160` |
| Prova vazia ou malformada | não dispensa a suíte: os dois `if` usam `!= 'true'`, e o agregador só dispensa com `true` exato | `release.yml:51`, `:110`, `:150` |
| Permissões por job | iguais ou menores: `contents: write` só na publicação; `actions: read` saiu do job que roda a suíte; o agregador não tem nenhuma | `release.yml:18-20`, `:52`, `:111`, `:137`, `:162` |
| Token ao alcance da suíte | não: `GH_TOKEN` só no passo da árvore e no da publicação; `persist-credentials: false` nos quatro checkouts | `release.yml:33`, `:171` |
| Ações por SHA | todas fixadas, com os mesmos SHA usados no `ci.yml` | `release.yml:22`, `:26`, `:99`, `:123` |
| Artefato trocado entre jobs | não leva à publicação: o download é só do run corrente; parte faltando, repetida, de outro total ou ilegível reprova; o artefato só decide o teto, e o resultado das partes vem de `needs` | `suite-partes.py:432-477` |
| Artefato chegando à publicação | não: o job `release` não baixa artefato nem usa cache; faz checkout próprio | `release.yml:156-171` |
| Parte vermelha que sai verde | não: `pipefail` no `tee`, sem `continue-on-error`, e a matriz só dá success com as 10 | `release.yml:90-92` |
| Teste que some na divisão | não: cada parte confere a divisão contra a descoberta inteira antes de rodar | `suite-partes.py`, `por_parte` |

Limite que já existia: código mesclado na `main` pode falsear a própria suíte. A barreira contra isso é a revisão do PR, e este diff não a altera.

## Testes alterados
Nenhuma garantia sumiu. `tests/test_forge.py` segue exigindo um único `write` no arquivo e lista fechada de jobs, agora cinco. `tests/test_suite_partes.py` segue exigindo que só a prova da árvore dispense a suíte e passou a contar onde o token aparece.

## Provas
- CI no head: execução 51400329538 concluída com sucesso, com a suíte em 10 partes, o teto de pulados, a instalação, a mutação das duas specs e os dois analisadores de workflow verdes. Pendente só o check que espera os pareceres.
- Local: classe `SuiteEmPartesNaRelease`, 10 testes, OK. Suíte e mutação não rodaram aqui.
- Não provado: o workflow só roda no push na `main`. O grafo com jobs pulados e o `if` da publicação foram conferidos por leitura, sem execução real.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática, sem disparar workflow, tag nem release. Os analisadores de workflow e a varredura de segredo não estão na estação; vale a execução deles no CI do head.

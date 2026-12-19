---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rede-doc
commit: 6065dfc3ee6ec42cccbe71d697a39256173f8a09
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-18
---
# Review de devops: v049 pesos-conferir-rede-doc (#1592, E1.2861)

Primeira rodada sobre 6065dfc3, diff inteiro contra a develop (base 573b5309). Gatilho: `scripts/pesos-do-ci.py`, peso das partes do CI. Aprovado.

- ci: 6065dfc3ee6ec42cccbe71d697a39256173f8a09 verde via 251f32ee27593b3de8cc04526707b909c3c0c8fb
- afrouxamento real: não

## Achados

## Detalhes
- O diff não toca `.github/`, `Dockerfile*`, `compose*` nem IaC: `scripts/pesos-do-ci.py` (`acusar` emite os motivos de chave antes da leitura da API), um teste, um mutante, uma linha da skill `ritmo-e-corte.md` (diz que `--conferir` exige rede e `GH_TOKEN`) e o fragmento de changelog.
- Segurança do pipeline: o script segue só lendo (nenhum workflow escreve, `R-MAIN`); o `except` genérico mantém o erro sem detalhe que traga o token; a nova saída só imprime motivos de chave, sem segredo.
- Custo (`R-CUSTO`): sem workflow, runner, cache ou artefato novos; usa a API do GitHub com o `GH_TOKEN` já existente, sem serviço pago. Nenhum check afrouxado, sem `continue-on-error` nem `[skip ci]` (`R-VERIFY`): afrouxamento real: não.
- CI lido com `gh pr checks 1592` (G3): o head do PR é 251f32ee, descendente de 6065dfc3 que só acrescenta pareceres em docs/qa, docs/reviews e docs/security; todos os checks concluídos e verdes (bateria, suíte 1 a 10, instalação 3.14, mutação do diff, catraca), sem pendente nem vermelho.
- Ferramentas: nenhuma de workflow precisou rodar (sem mudança em `.github/`).

## Custo e rollback
Zero minutos extras além da suíte do PR. Volta: reverter o commit 6065dfc3; nada a reimplantar.

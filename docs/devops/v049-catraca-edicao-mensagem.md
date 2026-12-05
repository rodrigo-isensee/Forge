---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-edicao-mensagem
commit: d22ae11f2d28e3ee6813391d350cb58a2313c400
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-05
---
# Review de devops: v049 (E1.432, PR 1214)

## Parecer
Aprovado. Sem achado bloqueante. Revisado por instância que não escreveu o código.

- ci: d22ae11f2d28e3ee6813391d350cb58a2313c400 verde
- CI, Catraca e Obsoletas concluíram `success` nesse sha (`gh run list` na branch).

## Detalhes
- `.github/workflows/catraca.yml:71`: novo `case` depois do `case` de falha fechada (linha 70). Só `failure` e `cancelled` chegam a ele (os demais valores já saíram com `exit 1` ou são `nenhum`, `timed_out`, `action_required` e `stale`, que não imprimem aviso). Veredito (rc 0, saída `espera=`), guarda e nomes dos jobs e do agregador não mudam.
- Redirecionamento `>> "${GITHUB_STEP_SUMMARY:-/dev/null}"`: com a variável ausente (execução local ou ensaio) grava em `/dev/null` e não quebra; no Actions ela existe e o resumo do job recebe o texto. Entre aspas, sem divisão de palavras.
- Injeção: `$ultimo` vem da API do GitHub (campo `conclusion`, vocabulário fixo) e só é interpolado em `echo` entre aspas, nunca em `eval` nem em expressão `${{ }}`. Nenhuma entrada nova não confiável no `run:`. `permissions`, SHAs de ações e `timeout-minutes` intocados.
- `pull_request` e rerun: o passo só roda no caminho de espera (rc 3 do script) e o `ultimo` é lido do head atual a cada execução; um rerun relê o último catraca e reemite o aviso, sem estado. A mensagem é informativa e não troca vermelho por verde: o agregador segue `catraca (conferência verde, falta rótulo)` e o `catraca` obrigatório continua pendente até o rótulo do dono.
- Sem `continue-on-error`, `[skip ci]`, check desligado ou teste pulado.
- `tests/test_catraca_rotulo_nao_cancela.py`, classe `MensagemDaEspera`: extrai o trecho real do YAML e o executa em `bash`, com `GITHUB_STEP_SUMMARY` apontando para arquivo temporário. Cobre `failure` e `cancelled` (texto no log e no resumo, rc 0, `espera=` na saída) e os demais valores (`nenhum` rc 0 sem texto; `success`, `skipped` e `in_progress` rc 1). Não cobre a ausência da variável (`/dev/null`), mas a forma é padrão do shell.

Ferramentas: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela tests.test_ci_local` (95 testes, OK); leitura do YAML com `yaml.safe_load` (ok); `shellcheck` presente na estação, mas o trecho é embutido em YAML e foi revisado à mão. Lacuna: `actionlint` e `zizmor` ausentes na estação (achado de ferramenta; quem instala é `scripts/preparar-estacao.sh`). Mudança em arquivo protegido de `.github/` pode pedir o rótulo `afrouxa-regra` do dono (aviso ao `tech-lead`); este diff só acrescenta uma mensagem e não afrouxa a catraca. Envio de workflow pelo dono, pois o token do bot não tem o escopo `workflow`.

## Custo e rollback
Sem minutos nem recurso novo (`R-CUSTO`). Rollback: reverter o commit; a espera volta a só registrar o motivo no log.

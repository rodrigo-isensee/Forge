---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-250-commits
commit: a86c3525b0f81a6cd66d561ed034d3a0d3b1a488
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
afrouxa: não
---
# Review de segurança: v049, PR 1454 (passo Publicações com 250 commits ou mais)

Gatilhos: CI e workflow (`.github/workflows/ci.yml`, protegido), controle de autoria dos pareceres (entrada da conferência CA1 e CA2 da ADR 0019).

## Escopo lido
Diff `a516d1ea..a4d79f89` inteiro: `.github/workflows/ci.yml:704-722`, `tests/test_ci_workflow.py:324-485`, `tests/mutantes/v049-catraca-publicacoes-ci-a1.json`, o fragmento em `changelog.d/` e `docs/reviews/v049.md` (parecer de outro portão, fora do domínio). Consumidor da lista: `tests/catraca.py:2453` (`conferir_publicacao`).

Republicação no `a86c3525` (junção da `origin/develop` pelo tech-lead, só arquivos de parecer do lado da branch): `forge-check parecer delta` de `a4d79f89..c89bdb65`, sem o que veio da base, dá "nenhum arquivo do domínio mudou · revalida: não". O parecer aprovado no `a4d79f89` (commit `f8b51d00`) segue valendo sem nova revisão.

## Guardas conferidas
- `ci.yml:707` segundo pai do checkout igual ao `HEAD_SHA` do evento: o checkout do evento é o commit de integração do servidor; o autor do PR controla o conteúdo dos commits, não os pais dele. Diferente ou ausente (sem `^2`, `rev-parse` falho): falha fechada. Teste `test_e1965_ataque_head_diferente_do_segundo_pai_derruba` e `test_e1965_ataque_git_que_falha_derruba`.
- `ci.yml:708` `rev-list` falho cai na guarda pela `pipefail` herdada pela substituição de comando; mesmo sem ela, a lista vazia cairia em `:709`. Teste `test_e1965_ataque_rev_list_que_falha_derruba_com_a_mensagem_da_lista`.
- `ci.yml:709` forma de sha de 40 hex, mínimo 250 e teto de 1000, antes de qualquer sha chegar ao caminho da API em `:714` (sem injeção pelo laço). Testes `..._git_com_menos_commits_que_a_api_derruba` e `..._lista_do_git_acima_do_teto_derruba`.
- `ci.yml:711` o head na lista segue valendo nos dois caminhos.
- Mutantes das guardas `:706` a `:709` em `tests/mutantes/v049-catraca-publicacoes-ci-a1.json`, cada um com o teste que o mata.

## Parecer forjado ou reprovado não passa
A lista do git é `HEAD^1..HEAD^2`: os commits alcançáveis do head e não da base atual, o mesmo conjunto que a API lista (sem o corte de 250). Ela não amplia o que o autor já controlava: commit alheio posto na branch já entrava pela API. A lista é só entrada; quem decide é `conferir_publicacao`, que segue filtrando o status pela conta antes de escolher o mais novo (M1.1, M1.2), exige o `commit:` igual à origem do status (M8.1), o comentário do mesmo PR (M6.1) e o sha256 íntegro (M5.1), em `docs/security/ameacas/g2-parecer-status.md`. Commit a menos na lista só produz `falta` ou `diverge` (fechado), nunca `vale`. Status `failure` mais novo da conta continua vencendo, então um reprovado não é escondido por commit extra.

## Nada afrouxa
Antes, 250 ou mais derrubava sempre (`ci.yml:704`, regra antiga); agora derruba salvo com a lista completa e conferida. A guarda antiga existia contra o truncamento, que a lista do git elimina; nenhum filtro de autoria, de contexto ou de veredito mudou, e o passo continua sem escrita (`permissions` só de leitura, `persist-credentials: false`). Observação ao Jarvis: a dispensa C8 cobre só os arquivos do dia a dia (`tests/catraca.py:1368`); o `ci.yml` está fora dela, então o rótulo do dono segue exigido por `R-CONFORMIDADE`, com ou sem este parecer.

## Teto de 1000
Seguro pelo lado da integridade: acima dele, falha fechada (`:709`). O custo é de disponibilidade: até cerca de 1000 leituras de statuses por rodada, perto do limite horário do token do job (comentário A6 em `:722`); estourar faz a leitura falhar e o passo cair fechado, sem abrir nada. Não é capacidade nova de quem abre o PR: cada envio já disparava até 249 leituras, e o número de envios é dele. Sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Os 21 testes de `tests.test_ci_workflow.PublicacoesDoPr` rodaram localmente no `a4d79f89`, verdes; a suíte inteira vale pelo CI abaixo (`R-REVIEW`). Ferramentas de varredura de workflow não usadas; revisão manual.

## Estado do CI
- ci: a86c3525b0f81a6cd66d561ed034d3a0d3b1a488 verde via 3f064d8a8d48c7d3a72d93889fa126ded783701d

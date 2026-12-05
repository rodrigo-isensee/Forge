---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-edicao-mensagem
commit: d22ae11f2d28e3ee6813391d350cb58a2313c400
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.431, código do E1.416 e E1.421, PR 1214)

## Gatilhos
Gatilhos: workflow do CI (`.github/workflows/catraca.yml`, check exigido `catraca`), controle da catraca anti-piora.

## Achados

## Sondas

## Detalhe dos achados
Diff lido: `086cb87f..d22ae11f` (dois commits). Os commits por cima (`6ced93de` review, `a518d7aa` QA) só tocam `docs/reviews/` e `docs/qa/`.

- **afrouxa: não.** A linha nova (`.github/workflows/catraca.yml:71`) vem depois do `case` que já decide (`:70`): só chega a ela quem já passou por `nenhum|failure|cancelled|timed_out|action_required|stale`; o resto segue saindo com `exit 1`. A linha nova não tem `exit`, não escreve em `$GITHUB_OUTPUT` nem em `$GITHUB_ENV`, e a saída `espera=` (`:72`) é a mesma de antes. Veredito, guarda e nomes de job e check iguais; nenhum caminho novo para verde.
- **Falha na escrita do resumo:** o passo roda com o shell padrão do Actions (`bash -e`); se o `>>` falhar, o passo sai diferente de 0 e a conferência fica vermelha (falha fechada, nunca verde). Sem `GITHUB_STEP_SUMMARY`, grava em `/dev/null` (E1.421), sem mudar o rc.
- **Injeção:** o texto é constante; a única interpolação é `$ultimo`, que nesse ramo só pode ser o literal `failure` ou `cancelled` (o padrão do `case` casa o valor inteiro), vindo da conclusão do check pela API, não do PR. Nenhum `${{ }}` novo, nenhum título, corpo, autor ou ramo do PR entra no log ou no resumo; o resumo é Markdown constante.
- **Token, permissão e gatilho:** `on:`, `permissions:` (topo `contents: read`; job com leitura), `concurrency` e `env:` fora do diff; nenhum token, segredo, ação nem chamada de API novos (a chamada `gh api` de `:69` é a de antes).
- **Mensagem:** só informativa; não pede nem dispensa o rótulo e não muda o que o dono decide (o rótulo `afrouxa-regra` segue sendo a decisão do afrouxamento).
- **Testes:** `MensagemDaEspera` (`tests/test_catraca_rotulo_nao_cancela.py:177-209`) roda o trecho real do YAML: `failure` e `cancelled` dão rc 0 com o aviso no log e no resumo e `espera=` na saída; `nenhum` dá rc 0 sem aviso; `success`, `skipped` e `in_progress` seguem com rc 1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, grep e os testes afetados; `zizmor`, `actionlint` e `gitleaks` ausentes do PATH (lacuna; nada instalado); nenhum mutante nesta máquina.

- ci: d22ae11f2d28e3ee6813391d350cb58a2313c400 verde
- detalhe: check-runs do d22ae11f pela API do GitHub, todos success ou skipped (suíte 1-10/10, bateria, catraca (conferência), instalação).
- suíte: d22ae11f2d28e3ee6813391d350cb58a2313c400 rc=0 módulos=test_catraca_rotulo_nao_cancela,test_ci_local
- detalhe: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela tests.test_ci_local` 95 OK, na cópia de revisão.

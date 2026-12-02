---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 9c17959d43ce4bfa5db024a30d73a093f1d45fa0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 · LIMPEZA-CANCELA-CATRACA (E14.1431, PR #1141, volta do E14.1401)

2ª rodada, só o delta `7731ecc2..9c17959d` lido por `forge-check parecer delta` (revalida: sim, `catraca.yml` mudou): `.github/workflows/catraca.yml` (passo novo no fim da conferência, 10 linhas), `tests/test_catraca_limpeza_nao_cancela.py` (2 testes), `tests/test_catraca_rotulo_nao_cancela.py` (docstring), `tests/mutantes/v048-limpeza-nao-cancela-catraca.json` (M3 a M5), `tests/mutantes/v048-rotulo-nao-cancela-catraca.json` (apagada), fragmento em `changelog.d/`. Dentro do teto H1.

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:84 · O ramo de falha fechada (`gh api` falhou → `exit 1`) não tem teste nem mutante: trocar esse `exit 1` por `exit 0` sobrevive (nenhum teste cita "falha fechada"/"não listou"). A linha tem M3 (filtro do jq), então a regra de um mutante por linha fecha; vale um M6 em cartão.

## Parecer
**Aprovado.**

- **A1 da rodada anterior (e da segurança) resolvido.** O passo lista as rodadas do `catraca.yml` no mesmo `head_sha` com `id` maior que a atual e sai 1 se houver alguma: a rodada velha, em série, não deixa mais `catraca` verde enquanto a nova espera na fila; a nova decide. O job tem `actions: read` (linha 38), então a API não cai no ramo de erro por permissão; o passo não tem `if:` nem `continue-on-error`, é o último da conferência (M5) e a falha leva o agregador ao nome `catraca` em vermelho. A pendente descartada pela fila também conta como mais nova, o que só torna a velha vermelha; a mais nova roda depois e decide. Sobra a janela de segundos entre o fim deste passo e a criação do job da rodada nova, aceitável.
- **Docstring** de `tests/test_catraca_rotulo_nao_cancela.py:1-3` agora descreve o modelo em série (A1 de review, QA e devops).
- **Spec apagada** `tests/mutantes/v048-rotulo-nao-cancela-catraca.json`: o `de` dela (`github.event.action != 'labeled'`) não existe mais e o teste que citava foi trocado; mantê-la quebraria `forge-mutante --todas`. Nenhuma referência fora dos pareceres antigos. As guardas atuais do grupo e do `cancel-in-progress` seguem com M1 desta spec.
- **Teste protegido trocado** (`test_os_demais_eventos_cancelam_a_obsoleta` → `test_nenhum_evento_cancela_a_rodada`): pela DECISÃO DO DONO 02/12 14:05, com o rótulo `afrouxa-regra` no PR; o conteúdo da regra fica mais forte (nenhum evento cancela).
- **Mutantes:** `bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json --processos 1`: M1 a M5 `morreu` (catraca.yml:23, obsoletas.yml:49, catraca.yml:84, 85, 87). Testes do item: `python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela`: 18 testes, OK. Os testes leem o YAML (workflow não executa local), como nas rodadas anteriores.
- **CI:** sem linha `ci:`. O GitHub Actions está em queda parcial: o `Revisar-sha` 9c17959d não tem run (`gh run list --commit` vazio); o descendente c8dcf765 (só `docs/devops/`) tem `catraca (conferência)` e a bateria curta verdes e a suíte (partes 1 a 10) pendente. A aprovação é do conteúdo; o merge espera o CI verde no head.
- **Commit:** `fix(catraca): ...` coerente, Conventional Commits; fragmento de changelog atualizado.

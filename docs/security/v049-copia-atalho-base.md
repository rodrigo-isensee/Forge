---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 82f495fb9379741012af9253a521e06ddad3e24d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-copia-atalho-base (PR 1556, E1.2531, revalidação)

## Gatilhos
Gatilhos: execução fora do sandbox, git sobre pasta que o agente escreve, ferramenta escolhida por caminho, origin privado sem credencial (O3)

## Achados
- A2 (recomendado) bin/forge-copia:1113 · não explorável: estado inalterado (fora do delta, segue como cartão ao tech-lead; detalhe na rodada de b9962b06, no git).

## Sondas

## Detalhe dos achados
Delta lido (`forge-check parecer delta`, b9962b06..82f495fb): no domínio só `scripts/jarvis:88-90`; fora, `tests/test_jarvis_base_abertura.py` e `tests/mutantes/v049-copia-leve-c4-3.json`.

**Delta, sem achado novo.** `scripts/jarvis:89` só troca o texto quando o registro não existe; `:90` distingue o registro vazio. Vazamento: o único dado na tela é o caminho do registro, que já saía em `:85` (rc 0) e no aviso anterior; fica em `$XDG_STATE_HOME/forge` do próprio usuário, no stderr dele, criado com `umask 077` (`:82`), com o nome do projeto saneado (`:80`). Do conteúdo do registro só sai a última linha, já passada por `sem_credencial` na forge-copia (A1 da rodada de 357ddab3, corrigido). Erro engolido: o `rc` e os segundos seguem no aviso nos três casos (não escrito, vazio, com saída); `[ -e ] || ...` não aborta sob `set -euo pipefail` (`:16`) e `ultima` é `local`. Teste `test_registro_escrito_e_vazio_nao_diz_que_nao_foi_escrito`; rodei o arquivo na cópia: 19 testes OK.

**A1 (rodada 357ddab3): corrigido, sem mudança. A2: aberto, não explorável, inalterado.**

CI: run 49770094816 no head 82f495fb9379741012af9253a521e06ddad3e24d, `completed success`; pendente só `bateria (espera parecer)`, que espera os pareceres; lido em 2026-12-16T11:39Z.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredor de segredos, SAST e auditor de dependências seguem ausentes no PATH (lacuna); o delta não tem dependência nem segredo.

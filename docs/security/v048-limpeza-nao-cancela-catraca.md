---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 9c17959d43ce4bfa5db024a30d73a093f1d45fa0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1433, volta do E14.1401, Catraca sem cancelamento por concorrência)

Volta por delta. Delta lido (`forge-check parecer delta`): `7731ecc2..9c17959d`. No domínio estão `.github/workflows/catraca.yml:76-85` (passo novo) e os dois testes. Fora do domínio ficam o fragmento do changelog e os mutantes. A rodada anterior está no git (`2d75f5cd`).

O head 9c17959d está sem CI: o GitHub Actions está em queda parcial, e `gh pr checks 1141` responde "no checks reported". Por isso não há linha `ci:`. Este parecer aprova o conteúdo de segurança. O merge ainda depende do CI do head todo verde.

Rodei localmente `tests.test_catraca_limpeza_nao_cancela` e `tests.test_catraca_rotulo_nao_cancela`: 18 testes, OK. Rodei `forge-mutante` sobre `tests/mutantes/v048-limpeza-nao-cancela-catraca.json`: M1 a M5 morreram.

## Gatilhos
Gatilhos: workflow de CI, check exigido da conformidade (catraca, rótulo do dono, ADR 0008)

## Achados
- A2 (recomendado) .github/workflows/catraca.yml:84 · o filtro é só head_sha: uma run do catraca.yml de outro PR no mesmo sha (fork aberto por terceiro sem escrita, que pode reeditar o próprio PR) e com id maior deixa vermelha a conferência deste PR, inclusive na nova tentativa. Filtrar também por evento, ramo e repositório de origem.

## Sondas

## Detalhe dos achados
**A1 da rodada anterior: corrigido.** O passo `:76-85` não tem `if:` e é o último da conferência. O teste `test_passo_da_rodada_nova_e_o_ultimo_da_conferencia` e o M5 provam isso. O passo lista as runs do `catraca.yml` com o mesmo `head_sha`. Se alguma tiver id maior, sai 1, e o agregador `catraca` sai `failure` no nome exato. Isso vale também no caminho da espera: a saída `espera` só muda o nome quando a conferência está em `success`. Se a API falhar, o passo sai vermelho (falha fechada). A injeção na consulta não é explorável: `HEAD_SHA` é hexadecimal do evento e `RUN_ID` é numérico. Os mutantes M3 e M4 matam a inversão do `>` e o `exit 0`.

Efeito lateral bom: a nova tentativa de uma run velha agora sai vermelha sempre que existe uma run mais nova no head. Isso fecha a parte da run velha no cartão do payload velho (`docs/security/v048-rotulo-nao-cancela-catraca.md`).

Resíduo aceito como inerente:
- A janela de segundos entre a leitura da API e o fim do agregador continua aberta.
- Quando o rótulo é revogado depois de a rodada verde já ter terminado, a rodada nova ainda não tem `catraca` durante a conferência. Essa janela já existia antes do PR. Quem a guarda é o `forge-fechar`, que exige todo check-run do head verde.

Premissa sem prova no CI: a rodada nova, presa na fila da concorrência (status `pending`), aparece na listagem de runs. Se não aparecer, a janela do A1 continua como antes, sem piora.

**A2, vermelho alheio pelo mesmo sha.** Evidência: `.github/workflows/catraca.yml:84`. O `select` só compara `head_sha` e `id`. Os check-runs e a lista de runs são do commit, não do PR. Caminho de ataque:
1. Um terceiro sem escrita empurra para um fork os mesmos commits de uma branch pública e abre um PR. Isso cria uma run do `catraca.yml` neste repositório com o mesmo `head_sha` e um id maior. A run nasce mesmo quando fica em `action_required`.
2. A conferência do PR legítimo que roda depois disso sai vermelha. A nova tentativa também sai vermelha, porque o id da run do fork continua maior.
3. Para recuperar, é preciso um evento novo no PR legítimo. O terceiro pode repetir o ataque editando o corpo do próprio PR.

Esse ataque não contorna nenhum controle (falha fechada), mas é negação de serviço do portão, introduzida por este delta. Nas 100 runs mais recentes não há sha compartilhado entre PRs. As promoções usam merge commit: o head do PR para a `main` é o merge da `homolog` (#1119 → #1120). Então o caso realista é o fork.

Severidade: baixa (disponibilidade). Correção mínima: acrescentar ao `select` `.event == "pull_request"`, `.head_branch == env.HEAD_REF` (`github.head_ref`) e `.head_repository.id == env.HEAD_REPO_ID` (`github.event.pull_request.head.repo.id`). Não usar `.pull_requests[]`, que vem vazio em run de fork. Mais um teste estático que exija os três filtros e um mutante que tire um deles. Esforço: P. Dono: `devops-engineer` (o envio fica com o dono do token com escopo `workflow`).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas usadas:
- leitura estática do delta;
- os testes locais;
- `forge-mutante`;
- leitura pela API das 100 últimas runs do `catraca.yml` e das runs da `develop` e da `homolog`;
- `gh pr list` das promoções.

Faltaram no ambiente o linter de workflow, o analisador de segurança de workflow e o varredor de segredos (lacuna, sem instalação; R-CUSTO).

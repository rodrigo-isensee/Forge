---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-parecer-qa-autor-da-volta
commit: 4e8a89284de5cf3e3924558b44161374a65ec85f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049 (E1.2669, PR 1578, revalidação da volta 1)

Delta lido: `forge-check parecer delta` de `9db4a429..4e8a8928`. No domínio: `bin/forge-check` (`veredito_trocado` com `fora` em :3651 e :3671; `parecer_publicado_na_volta` em :3763-3765) e `tests/test_forge_check_entrega.py:578-607` (os 3 testes novos). Fora do domínio: o fragmento do changelog e as specs de mutantes. Estas eu só conferi no CI.

Afrouxamento real: sim. Com o parecer trazido (o `parecer conferido` P do blob do head), as versões do próprio arquivo antes de P deixam de contar na troca de veredito. Antes da PR 1561, elas contavam desde o Base-sha. O afrouxamento agora é mais estreito que o da rodada anterior: as versões de outro arquivo da pasta voltam a contar desde o Base-sha (:3765, `fora=nome`), e tudo de P em diante conta, inclusive o próprio arquivo (:3763, sem `fora`). Sem P, nada muda: tudo conta desde o Base-sha. O título do PR traz o destaque `afrouxa-regra` com o motivo.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check entrega`, a guarda da troca de veredito do parecer de portão)

## Sondas

## Detalhe dos achados
Achado anterior:
- A1 (recomendado, `bin/forge-check:3759` da rodada anterior): corrigido. A minha sonda da rodada anterior agora é recusada. Ela grava o reprovado de X2 em `docs/qa/y.md`, apaga o y.md antes de P e grava o aprovado de X2 em `docs/qa/x.md`, com P conferido. Antes ela dava rc 0. Agora, rerodada sobre o head, dá rc 1 com `escopo: fora do declarado no brief "docs/qa/x.md"`. O caso virou teste: `test_pr_1578_reprovado_em_outro_arquivo_apagado_antes_de_p_segue_fora` (:596). O comentário em :3760-3762 e a docstring em :3651 agora descrevem o que o código faz.

Conferido no delta:
- `fora` compara o caminho completo da versão (`ls-tree -r --name-only`) com o `nome` do diff, que é o mesmo formato. Só o arquivo exato é dispensado: outro nome, uma subpasta ou um arquivo de nome parecido seguem contando.
- A janela de P em diante (:3763) inclui a árvore do próprio P (`versoes = [de] + shas`). Assim, o reprovado de outro arquivo que ainda está presente em P conta duas vezes, o que não abre brecha. O teste do presente em P está em :592, e a troca no próprio arquivo depois de P, com volta ao mesmo blob, está em :600.
- O git que falha em qualquer uma das duas chamadas conta como trocado: a falha continua fechada.
- Fiz uma sonda extra, que não é achado. O próprio x.md reprova X2, é apagado e é recriado aprovado em P: dá rc 0. É a mesma troca, do mesmo papel e no mesmo arquivo, que a PR 1561 aceita por desenho (o reprovado de X2 seguido do aprovado de X2 no x.md, dispensados antes de P). Apagar o arquivo no meio não dá ao autor nada além do que o caso aceito já dá.
- Os mutantes das três specs do diff morrem no CI do head (os jobs `mutação (specs do diff)` estão verdes). Também morrem nas guardas de :3763 (a troca no próprio arquivo depois de P, e o trazido que recusa sempre), de :3765 (o `fora` desligado e o trazido que dispensa a busca) e de :3671 (o `fora` que dispensa a pasta inteira). Localmente, o `forge-mutante` não rodou porque o semáforo de carga da máquina estava no teto. Os 10 testes do PR 1561 e do PR 1578 passam localmente.
- A suíte inteira está verde no CI do head 4e8a8928. Faltam só os checks que esperam o parecer e o rótulo do dono.

## Riscos aceitos e ferramentas
Não há risco aceito. Usei leitura estática, git, gh (só leitura) e o executor de testes local, com as sondas no scratchpad. O `forge-mutante` local foi recusado pela carga da máquina, e cito o CI no lugar dele. Não rodei a varredura de segredos: o delta não tem credencial e as fixtures são sintéticas.

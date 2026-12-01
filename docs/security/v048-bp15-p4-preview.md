---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p4-preview
commit: abc46418dfee53e73b219c2d15ff881614dcc7af
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, preview por PR no modelo de CI dos projetos (PR 1115, revalidação da volta 1, E14.1190)

Revalidação por delta (R-REVIEW): `forge-check parecer delta` no intervalo 61a0d8eb..abc46418. No domínio, só `templates/projeto/.github/workflows/ci.yml` (passo "Preview cabe no teto"); fora dele, `tests/test_modelo_ci.py`, `tests/mutantes/v048-bp15-p4-preview-2.json` e o fragmento do changelog. A 1.ª rodada fica no git (commit 2fb1c2e1).

- ci: abc46418dfee53e73b219c2d15ff881614dcc7af verde

Gatilhos: workflow de CI do modelo de projeto (ação de terceiro, artefato, condição de fork).

## Achados anteriores
- A1 (bloqueante, teto contornado por link simbólico e por arquivo esparso): corrigido. `ci.yml:84` mede agora com `du -sLm --apparent-size -- "$PASTA"`, que segue link como o envio da ação (`ci.yml:93`) e conta o tamanho aparente. Testes `Preview.test_link_dentro_da_pasta_conta_o_apontado`, `test_pasta_que_e_link_conta_o_apontado`, `test_arquivo_esparso_conta_o_tamanho_aparente` e `test_pasta_com_nome_de_opcao_e_medida`; mutantes M8 (`-sLm` → `-sm`) e M9 (sem `--apparent-size`).

## Sondas da revalidação
Rodadas contra o passo real, `ci.yml:83-90` extraído do head abc46418 e executado com `bash -e` (como o runner), GNU coreutils 9.4:
- S1 (link dentro da pasta, `dist/x -> ../grande` 5 MB, teto 1): rc 1, "'dist' tem 5 MB, acima do teto de 1 MB". Antes: rc 0 com 0 MB.
- S2 (pasta que é link, `link -> grande` 5 MB, teto 1): rc 1, "'link' tem 5 MB, acima do teto". Antes: rc 0 com 0 MB.
- S3 (arquivo esparso de 500 MB aparentes, teto 1): rc 1, "'esp' tem 500 MB, acima do teto".
- Link em laço de pasta (`laco/volta -> ../laco`): 0 MB, passa; o `du -L` reconhece o ciclo e não conta duas vezes, e o glob da ação também descarta o ciclo, então não há conteúdo além do medido.
- Link em laço puro (`l1 -> l2 -> l1`): o `du` falha e o passo fecha ("pasta 'l1' não encontrada").
- Nome começando por `-` (`-dist`, 3 MB, teto 1): medido e barrado; `--help` como pasta dá "não encontrada", sem virar opção (o `--` segura).
- Teto `x` e vazio: recusados pelo `case`; teto igual ao tamanho passa, um abaixo barra.
- Link para `/dev/zero` ou `/proc/self/environ`: medem 0 MB e passam; link para `/proc/self` faz o `du -L` percorrer o `/proc` até o limite de tempo. Sem caminho de ataque realista: só o escritor do próprio repositório põe isso na saída do build, e ele já pode editar o `ci.yml` no PR; o job tem `timeout-minutes: 15` (`ci.yml:61`), que limita o custo em minutos. Fica como nota, não achado.

Testes: `python3 -m unittest tests.test_modelo_ci` na cópia, 35 testes OK; a suíte inteira, no CI acima (workflow CI, run 46723071804, `success`, headSha abc46418).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, `gh` (checks e runs), `forge-check parecer delta`, bash e `du` para as sondas, `unittest`. Fora do PATH, lacuna já registrada: o varredor de segredos dedicado e os analisadores de workflow.

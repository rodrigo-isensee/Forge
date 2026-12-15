---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-c1
commit: d2f05a7ae08bf40bde28328ff1d197ef9a1581c0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2374, PR 1533, E1.2372 REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS, corte C1)

## Achados
- A1 (recomendado) bin/forge-check:5029 · `raiz` passa a ser o repositório do código e segue para testes_do_qa (5043) e o aceite de riscos no revalida (5068), que leem documentos: no modo de dois repositórios o QA não dispensa teste e o riscos-aceitos sempre revalida. Falha fechada; cartão para separar a raiz dos documentos da do git.

## Parecer
Aprovado no d2f05a7a. Primeira rodada, lista completa.

O que a etapa pede (E1.2372, só a parte do `parecer delta`): `--repo <clone>` vence a linha `Repositório de código:` do pedido, lida pelo `resolver_repo` de bin/forge_repo_codigo.py; o parecer segue lido da `--raiz` e commits, diff e branch passam ao repositório do código; caminho que não é repositório git sai com rc 3 (a recusa do `resolver_repo` com o rc dela); sem `--repo` nem a linha, `raiz` fica a mesma e nada muda. O `pedido:` fora de docs/pedidos/ (PedidoFora) e o pedido sem arquivo valem como sem declaração, sem traceback. Função nova pequena (bin/forge-check:4984), um propósito, nome claro; cerca de 25 linhas de código, dentro do teto H1.

Corte (julgado): a etapa manda "se passar de 150 linhas, um PR por comando, começando pelo parecer delta". O autor entregou só o `parecer delta` e deixou `proximo` e `entrega` para PRs próprios. Aceito: são três comportamentos (H1, um por item) e o `cmd_entrega` mistura as duas raízes em várias funções (briefs selados lidos da raiz e `sha_do_commit(raiz, branch)` no mesmo caminho, bin/forge-check:4243 em diante), o que exige passar duas raízes por toda a cadeia e passaria do teto somado aos outros dois. O changelog e o PR dizem o corte.
pendente: `proximo` e `entrega` com `--repo` e a linha do pedido (resto da E1.2372) sem commit nesta branch; precisam de etapa ou cartão próprio antes do fechamento do cartão REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS.

Testes: a classe `RepositorioDeCodigo` (tests/test_parecer_delta.py) tem 8 testes; rodei o bin/forge-check da base e 5 deles caem (os dois de leitura no código, o `--repo` que vence a linha e os dois de rc 3); os 3 restantes fixam o comportamento antigo. Com o código do head, os 12 do módulo passam. O texto do PR diz "5 de 6"; são 5 de 8 (ajuste de texto, não de código).

Mutantes: um por guarda em tests/mutantes/v049-repo-codigo-c1.json (8), mortos no CI (job "mutação (specs do diff)"); `forge-mutante --cobertura --base e2259c84` sem condição mudada fora de spec.

Regras de leitura do praticas.md que alcançam o diff: nomes e tamanho (ok), regras com ID e ADRs (R-FLUXO, PR em rascunho na develop; R-NEUTRO, nada do projeto de origem). Segurança do `--repo` e da linha: parecer do security-engineer (E1.2376), não refeito aqui.

- ci: d2f05a7ae08bf40bde28328ff1d197ef9a1581c0 verde

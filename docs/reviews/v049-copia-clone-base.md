---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 6db05c5ac863b36b36c4eb5dccb9c34d7dc17982
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, o clone usa a base de objetos conferida (PR #1488, corte C2 do COPIA-LEVE-DISCO, revalidação da volta 1)

O autor é outra instância do `tech-lead`, e este review é um portão independente. Esta é a revalidação E1.2195, sobre o head `6db05c5a`, só o delta `06413348..6db05c5a`. A 1.ª rodada (E1.2179, head `06413348`) aprovou com três recomendados. A segurança reprovou com o A1 dela (bloqueante) e o A2 (recomendado).

- ci: 6db05c5ac863b36b36c4eb5dccb9c34d7dc17982 verde

(`gh pr checks 1488`, run 49389423469 no head: as 10 partes da suíte, instalação, bateria (passos, python 3.14, verificações longas, pareceres, suíte verde), as 6 specs de mutação do diff (`v049-copia-leve-7.json` incluída), teto de pulados, árvore já provada, catraca e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.)

## Delta lido
`forge-check parecer delta docs/reviews/v049-copia-clone-base.md` deu `revalida: sim` (o `bin/forge-copia` mudou depois do parecer). Li os 4 commits de código (`80e98f4c`, `df75ec0c`, `2bf8b04a`, `6db05c5a`) e os 3 de pareceres. O diff de código soma 32 linhas em `bin/forge-copia`, além dos testes, das specs e do changelog.

## O que foi conferido
1. **A1 da segurança (cruzamento no clone e na sombra).** A conta do C1 foi extraída para `cruza_o_sandbox(*topos)` (`bin/forge-copia:795`), sem mudar o comportamento. A escrita da base (`:823`), a leitura no clone (`:855`) e a sombra (`:670`) passam a chamar a mesma função. No clone, os topos são o repositório de onde o comando roda (`rev-parse --show-toplevel`; fora de repositório, a pasta corrente) e a `--origem` local. Há teste para cada settings, para a origem local rodada de fora e para a subpasta.
2. **A2 da segurança (base com alternates).** `base_conferida` recusa a base com `objects/info/alternates` (por `lexists`, então link quebrado também conta) ou com `objects/` como link (`:860`). É a mesma recusa do conferir do C1. O teste prova os dois ramos com o blob trocado fora da base.
3. **A1 deste review (checkout da branch padrão).** O clone agora sai com `--no-checkout` (`:983`), e só o `switch` grava a árvore. O teste confere que, logo depois do clone, só existe o `.git`. Os três caminhos que eu tinha pedido estão cobertos: branch nova, branch padrão (`seguir_a_branch`) e `--d2`, cada um com a árvore inteira e o status limpo.
4. **Mutantes.** `forge-mutante --cobertura --base 06413348` lista toda condição mudada como declarada (`:823`, `:855`, `:860`, `:980` e `:983`). O `de` das specs antigas foi realinhado à linha nova do clone sem mudar a guarda (AR-12). Rodar os mutantes localmente foi recusado pelo semáforo da máquina (load1/nproc 1.00, com teto de 0.75). Por isso cito o job `mutação (specs do diff) (tests/mutantes/v049-copia-leve-7.json)`, verde no head, sem refazê-lo.
5. **Testes do item.** Rodei `python3 -E -s -m unittest tests.test_forge_copia_base tests.test_forge_copia_gc` em ambiente limpo (`env -i`): 42 testes, OK.
6. **Escopo e commits (H1).** O delta corrige os achados da rodada anterior sem trazer outro comportamento. As mensagens seguem Conventional Commits em português, e o changelog ganhou `### Corrigido` para o `--no-checkout`. Cito o parecer da segurança (`R-SEGURANCA`) sem refazê-lo.

## Achados
- A3 (recomendado) bin/forge-copia:925 · Sem mudança na volta: depois do C2, o --desligar quebra as cópias que usam a base (fatal: bad object HEAD) até o --atualizar. O help não avisa, e o critério de reversão não diz como dissociar (repack -a -d e apagar o alternates).
- A4 (recomendado) bin/forge-copia:670 · A sombra confere o sandbox em dirname(comum), que só é o topo do repositório quando o .git fica dentro dele (falha com --separate-git-dir ou GIT_DIR externo). O topo já existe em quem chama (:557); passá-lo deixa a conta igual à do C1.

## Sondas

## Parecer
**Aprovado.** A volta 1 corrige o A1 bloqueante da segurança e o A2 dela, e também o A1 deste review, que antes era recomendado. Cada guarda nova tem teste do ramo de falha e mutante declarado, verde no CI do head. O A3 continua recomendado e vira cartão depois do merge, como na 1.ª rodada. O A4 é novo, apareceu só pela leitura do delta, e também é recomendado: o caminho comum, com o `.git` dentro do repositório, está certo e testado.

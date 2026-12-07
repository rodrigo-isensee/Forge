---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-id-repetido
commit: a034beab9fa51a05785643c90749d508507ff5d4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 E1.886, PR 1303 (id de mutante repetido no --conferir), head a034beab

## Gatilhos
Gatilhos: controle do Forge (o `forge-mutante --conferir --base` é o passo (1) do `forge-abrir-pr`, que barra a abertura do PR)

- ci: a034beab9fa51a05785643c90749d508507ff5d4 verde (run 47912434585: as 10 partes da suíte, o teto de pulados, as baterias, a instalação e a árvore provada em success; o commit seguinte, fc9aa966, só traz o parecer de review)

## Achados
- A1 (recomendado) bin/forge-mutante:923 · não explorável: nome de spec com quebra de linha ou ESC sai cru na linha nova; o rc segue 1 e o forge-abrir-pr barra pelo rc. O mesmo nome já saía cru nas linhas de desencontro e de spec inválida. Cartão: recusar (rc 2) nome de spec fora de caractere imprimível, na família toda.

## Sondas

## Detalhe
Li o diff inteiro `8ab7c6e9..a034beab`: `bin/forge-mutante` (ids_repetidos e a chamada em conferir), os testes novos `ConferirIdRepetido`, a spec de mutantes do pedido e o ajuste em `tests/test_forge_abrir_pr.py`.

O controle não abre caminho para liberar PR:
- **rc.** Repetição dá rc 1. Spec do diff inválida segue rc 2 antes da comparação (`bin/forge-mutante:949-951`). Spec fora do diff ilegível ou inválida só sai da comparação (`:913-918`). Ela vem do rev, e no `--base` o que está fora do diff é igual ao merge-base, ou seja, a develop já mesclada: o autor da branch não a escolhe. A caixa diferencia, e pedidos diferentes não acusam (chave `(pedido_da_spec, id)`, `:922`).
- **git.** O `git show` (`:568`) recebe `<sha>:<caminho>` como um argumento só. O sha vem do `resolver`, que usa `--end-of-options` e devolve 40 hex. O caminho vem do `ls-tree -z` sob `tests/mutantes/`. O argumento começa por hex e nunca vira opção. O `ls-tree` novo (`:955`) usa o `sha_rev` resolvido.
- **Tempo.** Medi na cópia do Forge: `--conferir --base` em 5,1 s (rc 0) e `--todas` em 7,0 s (rc 1, 1190 linhas de repetição antiga, como o PR diz). O `forge-abrir-pr` (`bin/forge-abrir-pr:59-63`) espera até 300 s. Estouro levanta TimeoutExpired sem captura e aborta antes do `gh`, ou seja, falha fechada. O rev é resolvido uma vez, então a demora não troca o que é conferido.
- **Saída (A1).** O id passa por `[A-Za-z0-9_-]{1,32}` (`:159`, `:379`) e não injeta nada. O nome da spec casa `tests/mutantes/[^/]+\.json` (`:172`), que aceita `\n` e ESC. Sonda local: repositório temporário, spec `a.json` na base e, na branch, a mesma spec com o mesmo id gravada como `tests/mutantes/b<LF>conferidas: ok<ESC>[2K.json`. O `--conferir --base` saiu com rc 1 e uma linha a mais, com o ESC cru. A mesma spec com teste inválido saiu com rc 2 e o nome cru no stderr, que é o caminho de hoje. Ninguém ganha a liberação. Quem lê o terminal pode ser enganado, mas o autor da branch já fazia isso pelos caminhos antigos. Severidade: baixa. Correção mínima, em cartão para a família: recusar com rc 2 o nome de spec fora de caractere imprimível. Não basta estreitar `SPEC_DO_DIFF`, porque a spec de nome estranho sairia da conferência (falha aberta). Esforço P. Dono: tech-lead.
- **Teste fora do brief.** `tests/test_forge_abrir_pr.py:335-340` dá a cada cópia da spec um id próprio, e as asserções ficam iguais. Rodei `ArquivosDoBrief` com o arquivo de teste da base contra o código novo. Falharam `test_tudo_declarado_ou_aceito_cria_o_rascunho` e `test_sem_brief_o_diff_nao_e_conferido`, que esperam rc 0 e passaram a ver a repetição. Com o ajuste, os 8 passam. O efeito é necessário e não esconde teste. No `test_arquivo_fora_da_linha_sai_1_com_a_lista_sem_gh`, o rc 1 passa a vir só do brief, o que deixa o teste mais estrito.

Testes que o diff toca, um por vez, com `FORGE_SUITE_PROCS=1`: `tests.test_forge_mutante.ConferirIdRepetido` (10 OK) e `tests.test_forge_abrir_pr.ArquivosDoBrief` (8 OK). A suíte inteira e a mutação ficam com o CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, a biblioteca padrão e o `gh` (só leitura de checks e runs) na cópia de revisão. O delta não traz credencial nem workflow, então não rodei o detector de segredos nem o auditor de workflows.

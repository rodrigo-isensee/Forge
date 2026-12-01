---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: ea4d494bfbe024eeb3363c2ee4859be2b726acc8
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1099, E14.1065, volta 1)

Delta lido (`forge-check parecer delta`): `c1aa1f0b..ea4d494b`, no domínio só `bin/forge-check` (`reprovado_na_branch`, `parecer_sem_peso` e a isenção do M2 no `linhas_de_entrega`). Fora do domínio: os mutantes e `tests/test_conferencia_dois_pedidos.py`, que rodei (39 testes, OK).

- ci: ea4d494bfbe024eeb3363c2ee4859be2b726acc8 verde

(`gh pr checks 1099`: a suíte nas 10 partes, a bateria, a catraca, a instalação e o teto de pulados passam no run 46659141936, cujo headSha é este. Falta só `bateria (espera parecer)`, que espera os pareceres.)

Gatilhos: controle da fábrica (bin/forge-check, conferência de entrega), docs/regras/R-SEGURANCA.md

## Achados
- A3 (bloqueante) bin/forge-check:3467 · explorável: S6. O reprovado_na_branch só lê o mesmo nome. O autor apaga o reprovado do devops (x.md) e grava z.md aprovado com o Revisar-sha do brief novo selado: a entrega dá escopo ok, e o pr (2461) só lê o head, então o reprovado some.

## Sondas
- S1 · parecer de devops (portão chamado, não exigido) reprovado no Revisar-sha; o autor commita o mesmo arquivo com parecer: aprovado e o mesmo commit; entrega --etapa codigo · espera: escopo fora, rc 1 · obtido: escopo fora do declarado no brief, rc 1
- S2 · o mesmo que S1, com o aprovado do autor citando commit eeee...e (sha fora de qualquer brief) · espera: escopo fora, rc 1 · obtido: escopo fora do declarado no brief, rc 1
- S3 · review reprovado e parecer conferido no Histórico (M2); brief novo do tech-lead selado com Revisar-sha no head; o autor grava aprovado com esse commit, sem autoria (e com a autoria velha do reprovado) · espera: fora, rc 1 · obtido: fora (parecer não conferido ou superado), rc 1
- S4 · parecer de devops da própria branch sem âncora (commit eeee...e), trazido por merge de um ramo lateral · espera: escopo fora, rc 1 · obtido: escopo fora do declarado no brief, rc 1
- S6 · devops reprovado em docs/devops/x.md (Revisar-sha do brief 1); brief 2 do devops selado com Revisar-sha no head; o autor faz git rm x.md e grava z.md aprovado com o commit do brief 2 · espera: escopo fora, rc 1 · obtido: escopo ok (parecer de devops que a classe não exige) z.md, rc 0

## Estado dos achados anteriores
- A1: corrigido no nome do arquivo (bin/forge-check:3483-3492): o `commit:` tem de estar nos Revisar-sha selados, o `veredito_trocado` corre desde o Base-sha e o reprovado do mesmo arquivo na branch barra o aprovado. S1, S2 e S4 dão rc 1. O desvio pelo outro nome ficou de fora e é o A3.
- A2: corrigido (bin/forge-check:3787). A isenção do M2 exige `autoria_do_parecer`. O registro de autoria fica em `.forge/run/`, que nenhum papel grava (hooks/conformidade.json:39). S3 dá rc 1, também com a autoria velha do reprovado, porque o hash não bate.

## Detalhe dos achados
**A3 (alta).** Evidência: o `reprovado_na_branch` faz `rev-list ... -- nome` (bin/forge-check:3467) e só lê versões do mesmo caminho. O `veredito_trocado` lê a pasta inteira, mas só no mesmo `commit:`. Caminho de ataque: depois do reprovado do devops (ou da segurança, quando a classe não a exige), o Jarvis sela o brief da 2ª rodada com o Revisar-sha no head da volta. O autor commita `git rm docs/devops/x.md` e um `docs/devops/z.md` aprovado com esse sha. O x.md entra e sai no mesmo intervalo e não aparece na lista. O z.md passa como sem peso (S6). No `pr`, o `nao_exigidos_que_nao_aprovam` (bin/forge-check:2461-2483) só lê os arquivos do head, e o reprovado não aparece mais. O que o autor ganha: um portão chamado e reprovado é ignorado até o merge. Na develop o z.md sai fora do declarado, porque o `parecer_sem_peso` é deste PR. Correção mínima: o `reprovado_na_branch` lê a pasta do portão (`PASTA_E_REGRA[tipo][0]/` com as subpastas, como o `veredito_trocado`) e considera qualquer versão com `branch:` igual e `pedido:` no conjunto aceito (o slug ou um dos `pedidos`) com `parecer: reprovado`. O git que falha continua contando como reprovado. Teste: o S6. Esforço P. Dono: o autor do PR (dono do `bin/forge-check`).

## Ponto do autor: o `parecer_de_portao_da_branch` (ancorado, já na develop)
Ele é explorável na entrega, mas não chega ao merge. Sonda S5: o review reprovado no Revisar-sha do brief 1, o brief 2 do tech-lead selado com o Revisar-sha no head e o aprovado do autor com esse commit, sem `parecer conferido` no Histórico (M2 desligado). Esperado: fora, rc 1. Obtido: escopo ok (anexo do portão: parecer de tech-lead da própria branch), rc 0. Com o M2 ligado, este PR já o pega (S3). No `pr`, o portão exigido barra a versão sem o registro de autoria do papel (bin/forge-check:2258-2264) e o blob diferente do último `parecer conferido` (bin/forge-check:2226-2231). O furo fica na conferência da entrega e não vira merge enquanto o registro de autoria existir. Por isso entra como cartão e não nesta volta: está fora do delta, e a regra G1.2 manda o achado novo fora do delta virar cartão (docs/regras/R-REVIEW.md). Cartão para o dono do `bin/forge-check`: o `parecer_de_portao_da_branch` recusa o aprovado quando há um reprovado na pasta do portão desde o Base-sha (a mesma correção do A3), ou o ancorado vale só com `autoria_do_parecer` também fora do M2. Esforço P.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O recomendado do papel volta ao autor (docs/regras/R-SEGURANCA.md). Ferramentas: leitura estática. As sondas S1 a S6 rodaram no head, como teste local sobre o harness `PareceresDaBranch`, e o arquivo da sonda foi apagado. Nenhuma varredura de terceiros se aplica a este diff.

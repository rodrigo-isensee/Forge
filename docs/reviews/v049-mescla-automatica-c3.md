---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: c433908118aadbc2831bdd0807019ac715c5c303
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2734, PR 1586, 3º corte da mescla automática, RB5)

Primeira rodada, sobre o diff `549cf8cf..c4339081` (5 arquivos): `bin/forge-fechar` (+27 linhas de código, dentro do teto H1, um comportamento só), `tests/test_fechar_automatico.py`, as duas specs `tests/mutantes/v049-mescla-automatica-c3*.json` e o fragmento `changelog.d/v049-mescla-automatica-c3.md`. Conferi contra o RB5 e os casos CA8 e CA9 de `docs/security/ataques-mescla-automatica-develop.md` (E1.2575).

afrouxamento real: não. O diff só acrescenta paradas no `--disparo`, com falha fechada. Sem a opção, o caminho manual não muda, e o teste `test_sem_o_disparo_o_parecer_riscos_aceitos_segue_o_caminho_manual` cobre isso.

## Achados
- A1 (bloqueante) bin/forge-fechar:2640 · Sem o docs/<pasta>/<branch>.md, a busca cai em <pedido>.md sem conferir `branch:` nem `pedido:`. Na develop já existem docs/{reviews,qa,security}/v049.md aprovados de outras branches (S1). O RB5 pede o último parecer do PR. Sugestão: exigir `branch:` = $ref e `pedido:` = $pedido no parecer lido.
- A2 (bloqueante) bin/forge-fechar:2640 · Escolher pelo nome diverge do forge-check pr, que pega o parecer mais novo da branch com qualquer nome (bin/forge-check:2390). Um riscos-aceitos vigente noutro nome fica de fora e o merge sai pelo antigo (S2). Sugestão: a seleção do forge-check pr, ou parar na ambiguidade.
- A3 (recomendado) tests/test_fechar_automatico.py:346 · O teste do nome do pedido grava o p1.md como parecer da própria branch e não cobre o arquivo de outra branch. Somar o caso da S1, com parada esperada.

## Sondas
- S1 · melhoria/x sem docs/<pasta>/x.md e com docs/<pasta>/p1.md aprovado de `branch: melhoria/outro-corte` nas três pastas, forge-fechar p1 --ref melhoria/x --disparo · espera: rc=1, passo 3c, sem merge · obtido: rc=0, 1 merge
- S2 · a S1 mais docs/<pasta>/vigente.md `branch: melhoria/x`, `parecer: riscos-aceitos` nas três pastas · espera: rc=1, sem merge · obtido: rc=0, 1 merge

## Parecer
Reprovado, pelo A1 e pelo A2, que têm a mesma raiz: o parecer que o RB5 lê é escolhido pelo nome do arquivo, sem conferir que é desta branch.

- **A1.** `bin/forge-fechar:2639-2643`: se o `<branch>.md` falta, o `<pedido>.md` vale sem conferência. Nesta develop, os três `docs/*/v049.md` são aprovados, de `melhoria/v049-varredura-teste-declarado` e `melhoria/v049-teste-janela-sem-relogio`. Corrigir: comparar `campo_fm "$fm" branch` com `$ref` e `pedido` com `$pedido`, e parar se divergirem, com teste do ramo de falha e mutante na guarda nova. Severidade: bloqueia, porque é requisito (RB5) com gatilho provado.
- **A2.** O `forge-check pr` aceita o parecer da branch em qualquer nome da pasta (`documentos()` lê todos os `.md`). Por isso o vigente pode estar fora dos dois nomes que o RB5 procura. A correção do A1 fecha a S2 como está escrita, porque o antigo deixa de valer e a falta do `<branch>.md` para o merge. Mas não fecha um `<branch>.md` aprovado mais velho ao lado de um riscos-aceitos mais novo, desta mesma branch, com outro nome. Corrigir: a mesma seleção do `forge-check pr`, ou parar quando a pasta tiver mais de um parecer desta branch. Severidade: bloqueia.
- **A3.** Recomendado: o teste atual prova só o caminho feliz do fallback.

O resto está correto e coberto. `campo_fm` trata chave ausente (`#0`) e repetida (`#n`) sem confundir com valor. O veredito vem só do frontmatter, nunca do corpo. Valor com espaço, maiúscula, vazio, `00` ou `-1` para. O `aceite_usuario` só passa ausente ou `nao`. Toda leitura que falha para com a frase do passo 3c. A leitura é no `$remoto_sha` conferido no passo 2. As escolhas do autor (incluir `bugs_baixos`, conferir aceite e contagens nos três pareceres) apertam o RB5 e não o afrouxam.

Ferramentas (citadas, sem refazer): os jobs `mutação (specs do diff)` das duas specs passaram no head, e o shellcheck faz parte da bateria verde. À mão rodei só as duas sondas, com o harness `test_fechar_automatico.Automatico`, fora do clone e com ambiente limpo (`python3 -I`).

- ci: c433908118aadbc2831bdd0807019ac715c5c303 verde
gh pr checks 1586 no head: todos concluídos e verdes, com mutação, instalação e suíte 1 a 10. Pendente, à espera do parecer: `bateria (espera parecer)`.

---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.7
branch: melhoria/release-0.50.7
commit: 05eccffafe1ee353c71ec7807eeb389898ebf177
parecer: aprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: leva da 0.50.7 contra a main (release-0.50.7 E2.4, PR 1775)

Aprovado, sem bloqueante de segurança. No saldo, a leva aperta a leitura e o envio do git. Ela afrouxa cinco pontos, todos na tabela abaixo. A única recomendação é de texto do corpo do PR, a acertar antes da main.

Lido: `origin/main..05eccffa`, com a main em 74d493495. São 75 PRs já mesclados na develop (489e496f1) mais a marca. A leva veio de duas leituras antecipadas, até d4b561793 e até 489e496f1; por inteiro, agora, só a marca. O código da marca é idêntico ao da develop.

Gatilhos: CI/CD (`.github/workflows/`), controles do Forge (`bin/forge-check`, `hooks/`, `.githooks/`, `docs/regras/R-TETO.md`, `tests/config.json`), segredos e configuração (busca de credencial antes de salvar a área)

- ci: 05eccffafe1ee353c71ec7807eeb389898ebf177 verde

## Achados
- A1 (recomendado) bin/forge-check:7596 · O corpo diz que o #1744 só aperta. Medido: dois casos de arquivo grande que a main recusava agora são salvos, porque o limite passou a medir o que é gravado, não o arquivo da pasta. Declarar isso na linha do #1744, neste PR e nos da promoção.

## Sondas

## As três perguntas do pedido
- **O D1 está consertado?** Sim. A worktree nova seguida da atualização, com filtro na config do projeto, passa sem rodar o filtro (`bin/forge_versoes.py`, `_intactos_no_indice`). `tests/test_atualizar_git_neutro.py` passou aqui; a leitura antecipada mediu o mesmo código: de 2 para 0 em 5 de 5. O arquivo só com a data mudada segue recusado, para o lado seguro, e as notas dão a saída (`git status` antes).
- **As notas descrevem furo aberto?** Não. Li as 90 entradas da seção 0.50.7: dizem o que mudou e o que fazer. O aviso do problema já consertado saiu.
- **A tabela traz o `commit` e o `push` da área de controle sem os ganchos?** Sim, na linha "#1729 (um ponto)".

Os achados do meu parecer anterior, sobre 651580df5, estão fechados: o aviso nas notas perdeu o objeto, e a regressão foi consertada pelo #1776.

## O ponto do #1737: afrouxa
**Sim, e pequeno.** Vale o que o corpo diz; a leitura antecipada, que dizia não, fica corrigida aqui. O `forge-testes` recusa a prova com mudança não gravada (`bin/forge-testes:1631`), e o `forge-mutante` recusa a árvore suja com spec diferente da do commit (`bin/forge-mutante:2048`). Quando a única mudança está dentro de um submódulo, essas recusas não acontecem mais, e sai um aviso.

O alcance é curto: a troca de commit do submódulo segue contando, o Forge não tem submódulo, e a prova que vale para o merge é a do CI, que parte do commit. Em troca, as duas ferramentas passam a ler o git pelo caminho protegido. Severidade informativa.

## A guarda apagada no #1744
A condição que a catraca acusa (`bin/forge-check:7475` da main) não recusava nada: só descartava linha sem nome de arquivo ao ler a lista do git. A leitura nova (`_preparados`) separa os campos de outro jeito e não precisa dela.

**A leitura nova recusa tudo o que a antiga recusava? Quase.** Comparei as duas em área descartável, com 13 casos:

| Caso | main | esta versão |
|---|---|---|
| arquivo grande de nome simples, atalho, arquivo que vira atalho, repositório aninhado, credencial | recusa | recusa |
| arquivo grande com acento, aspas ou tabulação no nome, ou renomeado | salva | **recusa** |
| texto acima de 5 MB na pasta que o git grava com menos, pela conversão de fim de linha | recusa | **salva** |
| arquivo grande retirado do índice e ignorado, ainda na pasta: só a retirada é gravada | recusa | **salva** |
| arquivo comum | salva | salva |

O 13.º caso, arquivo grande na raiz, parou antes da guarda nas duas versões e não prova nada.

**Não é afrouxamento real.** O limite existe para o que é gravado e enviado. Nos dois casos, o gravado respeita o limite e passa pela busca de credencial. A lista ou o tamanho que o git não lê agora recusa; antes, a falha passava por lista vazia. As recusas novas têm mutante em `tests/mutantes/v052-area-limite-e-leitura.json`. A condição apagada não tem mutante, e o dono autorizou publicar assim, com `R-QA` no título.

## Afrouxamento
afrouxamento real: sim

A marca em si não afrouxa nada. Na leva contra a main, são cinco, os mesmos do corpo:

| PR | O que muda na regra | Situação |
|---|---|---|
| 1710 | `bin/forge-check` lê pedido de até 2.000.000 bytes, no lugar de 1 MiB, até 10/01/2027 | decisão do dono de 21/12; volta sozinho |
| 1715 | `R-TETO` e `tests/config.json`: tarefa pesada "pela carga e memória", no lugar de "uma de cada vez"; a suíte inteira segue uma por vez | decisão do Controlador por delegação do dono; só disponibilidade |
| 1726 | `hooks/vigia.py` avisa menos dentro de repositório aninhado registrado; arquivo mudado e commit novo seguem acusados | autorizado pelo dono em 24/12 |
| 1729 (um ponto) | o `commit` e o `push` que o `forge-check` faz na área de controle não rodam os ganchos dela | na tabela do corpo; a busca de credencial é do próprio `forge-check` e ficou mais forte |
| 1737 (um ponto) | mudança dentro de submódulo vira aviso no `forge-testes` e no `forge-mutante` | decisão do dono de 25/12 18:23 |

- **Os outros nove PRs de 25/12 não afrouxam:** o 1743 só aperta; o 1773 muda texto; o 1776 desfaz uma recusa que a main não tinha.
- **Catraca contra a main, rodada aqui:** acusa só o que o corpo lista: sete arquivos protegidos, os dois trechos do 1715, o teste renomeado do 1713, os dois testes com valor esperado trocado (1737 e 1777), o pulo do 1725 contado duas vezes e a condição do 1744.
- **Rótulo:** o PR para a main precisa do `afrouxa-regra` depois do último envio, com `R-CONFORMIDADE` e `R-QA` no título.

## A marca
- **Versão:** as duas `plugin.json` em 0.50.7, os 75 fragmentos apagados e a seção com 90 entradas.
- **Mutante novo:** `tests/mutantes/release-0.50.7.json` é só dado de teste, sem isenção; o teste que ele cita passou aqui, e a mutação do CI também.
- **Depois do corte:** a develop segue em 489e496f1 e a main em 74d493495.

## Limites
- Suíte e mutação completas não rodaram aqui; vale o CI. Ele tem a develop como base: a rodada com a base main só se conhece no PR para a main.
- O `forge atualizar` inteiro e a abertura automática não foram ensaiados.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- **CI de 05eccffa:** runs 51850409214, 51850409128 e 51850409109, `success`: suíte 10 de 10, instalação, mutação da spec do diff e catraca.
- **Rodado aqui:** 96 testes de três módulos (atualização com filtro, área de controle e leitura em lote), OK; a comparação da guarda; a catraca contra a main; `scripts/verificar-contribuicao.sh`, sem segredo no diff contra a develop.
- **Lacuna:** varredor de segredos e analisadores de workflow não estão no PATH.

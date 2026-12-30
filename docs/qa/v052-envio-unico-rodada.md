---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rodada
commit: 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: envio único por rodada (v052 E900.1307)

Reprovado por um bloqueante (A1). O caminho da primeira rodada funciona. Na revalidação em que um parecer segue valendo por herança, a junção recusa, e o texto novo deste PR não deixa a saída pelo `git push`.

afrouxamento real: não. O diff não tira nem abranda conferência, recusa ou exigência; o risco é de volta a mais, não de controle mais fraco.

Comentário sobre o CI do head, lido por `gh pr checks 2032`: concluídos e verdes fora `pareceres` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo.

- ci: 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4 verde

## Achados
- A1 (bloqueante) bin/forge-check:12258 · Revalidação com parecer herdado: `forge-enviar-pareceres` recusa "falta o commit de" (reproduzido) e o texto novo só libera o push no commit de 2 arquivos. Correção: liberar também quando o papel que falta está `revalida: não`, aqui e em envio-de-parecer.md, item 3.
- A2 (recomendado) bin/forge-check:5238 · Parecer em `.forge/pareceres/melhoria/x/qa.md`, `docs/qa/` ou sem a pasta: a recusa sai com `<pedido>/<tipo>`, não o caminho certo (reproduzido). Correção: ler o frontmatter sempre que o arquivo existir, não só com o caminho já na forma.

## A1: evidência
Repositório de teste local, `gh` falso, projeto com classe C (os três exigidos), ferramentas do head.

1. Rodada 1: três pareceres, QA reprovado, um envio. Saiu `fim=ok pr=7 pareceres=3 envios=1`.
2. Conserto só em `tests/test_app.py`. `forge-check parecer delta` da postura de segurança: `revalida: não`; review e QA: `revalida: sim`.
3. Review e QA publicam e commitam no head novo. Envio: `forge-enviar-pareceres: falta o commit de: parecer-seguranca; nada foi enviado`.
4. Um papel só (QA), no head já enviado: `falta o commit de: parecer-review, parecer-seguranca; nada foi enviado`.

Causa: o agregado que o `parecer publicar` grava conta só os status do commit publicado, e a junção exige o que ele diz faltar. A conta da junção é a mesma da `develop`. O que muda neste PR é o texto: na `develop`, o parecer sozinho e qualquer junção recusada saíam por `git push`; aqui o sozinho vai para a ferramenta e o push fica só para o commit de 2 arquivos.

No Forge: os três são exigidos em PR para a `develop`, e conserto só de teste ou documentação deixa a postura de segurança em `revalida: não`. Então acontece em PR real com essa forma de volta, pela leitura do código. No 2032 ainda não houve volta. Sem o push, o fecho fica parado ou pede parecer repetido.

Não verificado: se o `forge-check parecer agregar` rodado à mão antes do envio destrava a junção. No repositório de teste ele recusou por autoria e gravou o agregado `pending`; o envio seguinte saiu com `o status pareceres do head não diz quais pareceres o PR exige`. Nenhum texto do fluxo o manda rodar ali.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 três cópias, um envio, três linhas | CT-01 | 3 pareceres | passou |
| CA-2 a conferência da entrega aceita as linhas como saíram | CT-02 | etapas codigo, review, qa, seguranca | passou |
| CA-3 falta um dos três | CT-03 | 2 de 3; cópia sem commit | passou com ressalva |
| CA-4 parecer feito em outro head | CT-04 | head diferente | passou com ressalva |
| CA-5 pasta errada: a recusa diz o caminho certo | CT-05 | 6 caminhos | parcial (A2) |
| CA-6 volta parcial sem envio à mão | CT-06 | 1 e 2 papéis | falhou (A1) |
| CA-7 parecer sozinho sai pelo mesmo comando | CT-07 | 1 cópia na 1ª rodada | passou |
| CA-8 o que o brief diz das sondas confere | CT-08 | texto livre | passou |

## Cenários e resultado real
- CT-01: `parecer publicar` real em três clones, um `forge-enviar-pareceres`: rc 0, um envio, três linhas com o commit que ficou na branch.
- CT-02: linhas coladas no `## Histórico`; `forge-check entrega` saiu rc 0 nas quatro etapas, os três documentos como anexo do portão; `forge-check docs` ok. Com os briefs de portão selados, a entrega também passa sem as linhas: o teste prova que elas não são recusadas, não que mudam o veredito.
- CT-03: `falta o commit de: parecer-qa; nada foi enviado`. Diz o que falta, não o que fazer. Recusa anterior a este PR.
- CT-04: `o HEAD não é um commit só sobre o head do PR (<sha7>)`, com o caminho da cópia; branch intacta. A cópia sem commit dá a mesma frase. Não diz o que fazer; anterior a este PR.
- CT-05: pasta `x`, nome `x.md` e pasta `melhoria-x`: a recusa trouxe o caminho certo e, seguindo só a mensagem, publicou (rc 0). Os outros três: A2.
- CT-06: ver A1.
- CT-07: coberto pelo módulo afetado, com o agregado em sucesso.
- CT-08: texto livre em `## Sondas` é recusado; a linha `- S1` na forma publica.

## Testes e mutação
- `python3 -m unittest tests.test_pareceres_envio_unico`: 39 testes, OK.
- Vermelho na base `01d3db6d`, no mesmo módulo: `prova (asserção)=4; não prova (passa na base)=35`. Os que provam: a linha de parecer conferido, o parecer sozinho, a receita do revisor e o push único da volta.
- Suíte e mutação: CI do head (`suíte` 10 partes e `mutação (specs do diff)` com `tests/mutantes/v052-envio-unico-rodada.json`, verdes). `forge-mutante --cobertura` na base do brief não listou condição sem mutante.
- O módulo não tem caso com o agregado dizendo faltar um parecer herdado; o conserto de A1 pede esse teste se for feito na ferramenta.
- Acessibilidade e E2E de tela: não se aplicam (ferramenta de linha de comando).

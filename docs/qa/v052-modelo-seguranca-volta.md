---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-seguranca-volta
commit: 821ed1e337705e75819a7ec4de850cfc7329450a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, modelos de parecer de segurança na volta (PR 1937, E900.654)

- ci: 821ed1e337705e75819a7ec4de850cfc7329450a verde
  Lido por `gh pr checks 1937`, com o head do PR no mesmo sha; o que está pendente só espera o parecer.

afrouxamento real: não. O diff só acrescenta linhas (3 em cada modelo e 2 no fragmento de changelog), nenhuma linha saiu nem mudou e nenhum código, teste ou configuração foi tocado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Fechado em prosa passa pela conferência | CT-1 | bloco vazio | passou |
| Aberto no bloco passa pela conferência | CT-2 | um bloqueante | passou |
| Os dois juntos passam e só o aberto é lido | CT-3, CT-4 | fechado e aberto no mesmo parecer | passou |
| As formas erradas continuam recusadas | CT-5 a CT-7 | bloco vazio em reprovado, prosa no bloco | passou |
| Quem lê o modelo sabe onde pôr cada um | CT-8 | primeira leitura | passou |
| As duas linhas dizem a verdade e nada saiu | CT-9 | os dois modelos | passou |

## Cenários e resultado real
Pareceres montados em pasta temporária a partir de `docs/security/_modelo.md` e de `templates/projeto/docs/security/_modelo.md`, conferidos pelo `forge-check docs` (modo estrito) e pelo leitor do bloco da cópia revisada. O resultado foi o mesmo nos dois modelos.

- CT-1: `aprovado`, fechado em `## Detalhe dos achados`, bloco vazio: aceito, o leitor não devolve achado.
- CT-2: `reprovado`, aberto no bloco: aceito, o leitor devolve o aberto como bloqueante.
- CT-3: `reprovado`, um fechado em prosa e outro aberto no bloco: aceito, o leitor devolve só o aberto.
- CT-4: o mesmo de CT-3 com `riscos-aceitos`: aceito pelo `forge-check docs`. O aceite do usuário é conferido em outro passo e não foi exercitado aqui.
- CT-5: `reprovado` com o bloco vazio: recusado (`parecer reprovado sem achado bloqueante`).
- CT-6: a prosa do fechado dentro do bloco: recusada (linha fora do formato).
- CT-7: o estado escrito na própria linha do bloco: recusado (linha fora do formato).
  CT-5 a CT-7 rodaram numa só chamada, que saiu com rc=1 e uma violação por arquivo.
- CT-8: os modelos dizem o destino de cada caso (fechado: fora do bloco, em `## Detalhe dos achados`, com a prova; aberto: no bloco, com o mesmo id, e o veredito que o acompanha). A seção citada existe nos dois modelos e no esqueleto de `forge-check parecer novo`. Sem contradição com o parágrafo do formato do bloco nem com o do parecer curto.
- CT-9: os dois modelos são iguais byte a byte; `git diff --numstat` contra a base dá só acréscimos.

`forge-check docs --base develop`: `docs: ok`. A suíte e a mutação são as do CI; o diff não tem teste nem spec de mutante, então não há vermelho antes do verde a mostrar. Acessibilidade e E2E não se aplicam.

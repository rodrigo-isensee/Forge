---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-no-brief
commit: 75fb5e81631d51e8a48695a24045e371464cb448
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, PR 2037 (o brief de código manda abrir o rascunho no primeiro commit, E900.1320)

Aprovado, com um recomendado (A1).

- ci: 75fb5e81631d51e8a48695a24045e371464cb448 verde

`gh pr checks 2037` no head: as 10 partes da suíte, a mutação, a instalação e a catraca (conferência) em `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes.

Os testes e os briefs gerados são de 897f3cc8. O head revisado é o merge da develop 09edac6e sobre ele, sem conflito: o patch-id do diff contra a develop, fora das pastas de parecer, é o mesmo antes e depois (0abb0a0e). Os testes não foram refeitos.

afrouxamento real: não. Só muda o momento de abrir o rascunho, e o merge segue exigindo pareceres, checks e rótulo no head final; o risco é gastar mais execuções de CI se o autor enviar muitas vezes.

## Achados
- A1 (recomendado) bin/forge-check:12304 · com PR já aberto ou gh sem resposta, o brief de código cresce 46 bytes (5804 para 5850, mesmas linhas); sem PR encolhe 54. Correção mínima: cortar ao menos 46 bytes de texto repetido na mesma linha da prova do CI.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief de código do Forge traz a frase uma vez | CT-01 | PR ausente, aberto, `gh` com erro | passou |
| Projeto fora do Forge não muda | CT-02 | `.forge/versao` presente | passou |
| Briefs de review, QA e segurança não mudam | CT-03 | três papéis de parecer | passou |
| Tamanho do brief não cresce | CT-04 | três estados do PR | parcial (A1) |
| O selo aceita o brief gerado | CT-05 | brief preenchido, PR ausente e aberto | parcial: conferência aprovada; selo não gravado |
| A volta segue certa | CT-06 | brief anterior selado | parcial: leitura do código e suíte do CI |
| Guia deixa de dizer o contrário na seção pedida | CT-07 | seção `PR só para ver o CI` | passou |

## Cenários e resultado real
Briefs gerados pelo `forge-check brief gerar` em clones descartáveis, na base `6405e843401b` e em `897f3cc8f028`, com um pedido de exemplo e `HOME` próprio.

- CT-01: com a mudança, a frase aparece uma vez no brief de código (PR ausente, aberto e `gh` com erro); na base, nenhuma.
- CT-02: no projeto, os quatro briefs são iguais antes e depois, fora o `Base-sha` e o `Revisar-sha` de cada repositório de exemplo; a frase não aparece.
- CT-03: no Forge, review, QA e segurança só diferem no `Revisar-sha`, que é o head de cada clone.
- CT-04: brief de código em bytes, base para mudança: PR ausente 6104 para 6050; PR aberto 5804 para 5850; `gh` com erro 5804 para 5850. Sempre 53 linhas.
- CT-05: `forge-check brief <arquivo>` no brief preenchido (PR ausente e PR aberto): `resultado: aprovado`. O `brief selar` é da sessão principal e nenhum selo foi gravado aqui.
- CT-06: o `gerar --volta` exige o brief anterior selado, então não foi gerado aqui. Em `gerar_volta`, o bloco `Pronto quando` do brief anterior é copiado e a prova nova do CI não repete a frase nem a nota de PR ausente.
- CT-07: a seção cita a ordem de 30/12 e a troca da decisão de 03/11; o trecho protegido `Não abra PR para ver o CI` continua.

Sem PR, a nota nova (`até o PR abrir, relate ...`) continua valendo quando o brief é lido depois da abertura; a antiga afirmava que a branch não tinha PR.

## Vermelho antes do verde
`forge-testes --vermelho 6405e843401b0e7b7f8ed76587f17d6d5440ac37 --modulos test_brief_rascunho_primeiro_commit`:

```
vermelho: base=6405e843401b head=897f3cc8f028 módulos=test_brief_rascunho_primeiro_commit (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-rascunho-no-brief.md, docs/fechamento-integrador.md
mantidos no HEAD: tests/mutantes/v052-rascunho-no-brief.json, tests/test_brief_rascunho_primeiro_commit.py
...test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez · H=ok · B=falha · prova (asserção)
...test_guia_manda_o_mesmo_e_registra_a_troca_da_decisao · H=ok · B=falha · prova (asserção)
...test_parecer_e_projeto_fora_do_forge_ficam_sem_a_ordem · H=ok · B=ok · não prova (passa na base)
...test_sem_pr_a_prova_segue_pendente_e_nao_descumprida · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=3
```

O terceiro é guarda do que não muda.

## Mutação e suíte
- `bin/forge-mutante --cobertura --base 6405e843401b0e7b7f8ed76587f17d6d5440ac37`: rc=0, nenhuma condição mudada sem mutante.
- Mutantes: check `mutação (specs do diff) (tests/mutantes/v052-rascunho-no-brief.json)` do CI, verde em 75fb5e81.
- Suíte: só no CI do PR, no mesmo sha; local, apenas o módulo novo.

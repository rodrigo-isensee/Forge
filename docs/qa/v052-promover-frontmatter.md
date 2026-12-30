---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promover-frontmatter
commit: 87dff68494901e8813c1708f3c5c03a0791be3ca
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, cabeçalho do parecer na promoção (E900.925, PR 1982)

A promoção passa a parar no parecer aprovado com cabeçalho malformado. Cabeçalho limpo, com CRLF ou com linha em branco segue passando.

- ci: 87dff68494901e8813c1708f3c5c03a0791be3ca verde

(check-runs do sha: 28, nenhum concluído fora de `success` ou `skipped`; o `gh pr checks 1982` deixa pendente só `bateria (espera parecer)`.)

afrouxamento real: nenhum. A mudança só acrescenta recusas: o `aprovado` ganha a conferência do cabeçalho, e a isenção de `contrato: 0` passa a exigir também a abertura `---` cortada no LF.

## Plano
- Caminho feliz: cabeçalho limpo, com CRLF, com linha em branco, com os dois, com lista.
- Erros: chave indentada, repetida, maiúscula, lista sem fecho, linha fora de `chave: valor`, CR solto, U+2028, sem abertura, sem fechamento, BOM.
- Regressão: todos os pareceres da develop, pela conferência da develop e pela do head.
- Permissões e acessibilidade: `n/a` (script de linha de comando, sem tela nem perfil).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Limpo, CRLF e linha em branco passam | `test_aprovado_com_crlf_ou_linha_em_branco_no_cabecalho_passa` e sonda | formas aceitas | passou |
| Malformado para, com o nome do arquivo | `test_aprovado_com_cabecalho_malformado_para` e sonda | abertura, separador, repetição, coluna | passou |
| Mesmo critério do `forge-check` | `test_mesmo_veredito_que_o_forge_check` e sonda | abertura do cabeçalho | passou |
| Nenhum parecer da develop passa a ser recusado | conferência sobre os documentos da develop | acervo existente | passou |

## Cenários e resultado real

### Develop e head lado a lado
Repositório descartável, remoto local e `gh` falso; só `--dry-run`. A base é o `Base-sha` c21712d9345f7c7fbe82cdf48d26b31984b73ab2. A coluna `forge-check` é o `ler_frontmatter` sobre o texto como gravado.

| Cabeçalho | develop | head | forge-check |
|---|---|---|---|
| limpo; CRLF; linha em branco; os dois; `---` com espaço no fim; chave sem espaço; lista | passa | passa | passa |
| chave indentada; repetida; maiúscula; lista sem fecho; item de lista; comentário; linha sem dois-pontos | passa | para | para |
| CR solto num campo; CR solto na primeira linha | passa | para | para |
| U+2028 no meio de um valor | passa | para | passa |
| sem abertura; sem fechamento; BOM; `reprovado` limpo | para | para | para |

No U+2028 o head é mais estrito que o `ler_frontmatter`; é o critério já escrito no `frontmatter_limpo` antes deste PR.

### Acervo da develop
`conferir_pareceres` sobre `origin/develop` (d8b7d1c03961632f829477df3e4ba6ae86518a5c) contra a árvore vazia, 4655 arquivos `.md` nas quatro pastas: a develop recusa 4 e o head recusa os mesmos 4. Novos no head: nenhum. Deixaram de ser recusados: nenhum.

### Vermelho antes do verde
`bin/forge-testes --vermelho c21712d9345f7c7fbe82cdf48d26b31984b73ab2 --modulos test_promover_homolog` (rodado como root; uma primeira tentativa foi encerrada pelo prazo externo de 590 s, sem veredito).

```
vermelho: base=c21712d9345f head=87dff6849490 módulos=test_promover_homolog (restrito por --modulos)
revertidos à base: changelog.d/v052-promover-frontmatter.md, scripts/promover-homolog.py
mantidos no HEAD: tests/mutantes/v052-promover-frontmatter.json, tests/test_promover_homolog.py
tests.test_promover_homolog.LeitoresConcordam.test_mesmo_veredito_que_o_forge_check · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.Pareceres.test_aprovado_com_cabecalho_malformado_para · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=90; prova (asserção)=2
rc=0
```

O teste de CRLF e linha em branco passa na base, como esperado: ele guarda o que não podia mudar.

### Mutação
A rodada é a do CI, no mesmo sha: check-run `mutação (specs do diff) (tests/mutantes/v052-promover-frontmatter.json)`, verde. Cobertura conferida aqui, contra o diff (as duas linhas de guarda mudadas, sem `and` nem `or` novo):

```
base=c21712d9345f7c7fbe82cdf48d26b31984b73ab2 mb=c21712d9345f7c7fbe82cdf48d26b31984b73ab2 rev=87dff68494901e8813c1708f3c5c03a0791be3ca
coberta · scripts/promover-homolog.py:119 · declarado, não provado
coberta · scripts/promover-homolog.py:183 · declarado, não provado
```

(A saída também lista os mutantes de cada linha; o `declarado, não provado` é próprio do `--cobertura`, que não roda teste.)

### Suíte
Não rodada aqui: é a do CI (check-runs `suíte`, partes 1 a 10, verdes no sha). À mão, só `tests/test_promover_homolog.py`, pelo vermelho acima.

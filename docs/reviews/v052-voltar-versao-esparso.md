---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: de5712205584f68826d7d298424fc34aede99d06
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, volta de versão com checkout esparso (PR 1784, E900.330 e E900.343)

## Achados
- A1 (recomendado) bin/forge-voltar-versao:78 · com esparso ligado e a marca S mantida pelo git no arquivo restaurado, a volta sai 0 sem registrá-lo nem avisar; simulado no git 2.53 com `sparse.expectFilesOutsideOfPatterns`; avise quais arquivos ficaram fora
- A2 (recomendado) bin/forge-voltar-versao:81 · com esparso ligado e git 2.31 a 2.33, a mensagem diz só que o `git add` falhou; dizer que esse caso pede o git 2.34 poupa a investigação

## Parecer
**Aprovado.** O diff faz o que o item pede, num comportamento só: com o checkout esparso ligado, a volta passa a registrar os arquivos de `.forge/` que ficaram fora do cone. São 4 linhas somadas e 2 tiradas no script.

afrouxamento real: não. Nenhuma regra, teste ou trava sai. O filtro do `skip-worktree` e a parada quando o `git add` falha continuam. Na spec de mutantes antiga, as duas entradas mudadas só acompanham a linha nova e guardam o mesmo comportamento.

### Perguntas do brief
**A leitura é a menor que resolve, e vale em cópia ligada?** Sim para as duas. É uma leitura de config, como booleano, feita na pasta do projeto, e o git resolve ali a config própria de cada cópia. Conferido em repositório de brinquedo:

| Caso | Leva `--sparse` | Registro |
|---|---|---|
| esparso só na cópia ligada, volta nela | sim | completo |
| esparso só na principal, volta na ligada | não | completo |
| esparso sem o modo cone | não medido | completo |
| índice esparso | não medido | completo |

**O limite com git 2.31 a 2.33 é aceitável?** Sim. A opção não está no `git add` do 2.33 e está no do 2.34 (lido no código-fonte do git). A falha só alcança quem tem esparso ligado e git nessa faixa; ela é explícita, sai 1 e deixa os arquivos restaurados no disco. Sem esparso, o comando é o de antes. O corpo do PR declara o limite, inclusive que um caso que funcionava deixa de funcionar. Não reproduzido: aqui só há git 2.53.

### Sobre o A1
O git tira sozinho a marca S do arquivo presente no disco a partir do 2.36 (a rotina está no código-fonte do 2.36 e não no do 2.35). Antes disso, espera-se que o arquivo restaurado fora do cone continue marcado e o filtro o pule. Comparação com a `develop`, com a marca mantida pela config:

| A atualização | `develop` | este PR |
|---|---|---|
| só mudou arquivo fora do cone | sai 0, registro parcial | igual |
| também apagou arquivo fora do cone | sai 1, nada registrado | sai 0, registro parcial |

Não bloqueia: o registro parcial com saída 0 já existe na `develop`, o arquivo restaurado fica no disco, o filtro é decisão anterior e o efeito nas versões 2.34 e 2.35 foi simulado, não reproduzido. No caso comum, com a marca tirada pelo git, a `develop` falha e o PR registra tudo.

### Checklist
- Nomes, tamanho e duplicação: sem reparo; o comentário diz o porquê da condição.
- Testes: `tests.test_voltar_versao_esparso` e `tests.test_atualizar_grava_git_neutro`, 34 testes, OK. Cobrem ligado, ausente, desligado depois de ligado, valor escrito de outro jeito, marca posta à mão e falha do `git add`.
- Mutação: os dois jobs das specs do diff estão verdes no CI.
- Fragmento em `changelog.d/`, critério de reversão e medida presentes; os dois commits são coerentes.

- ci: de5712205584f68826d7d298424fc34aede99d06 verde

Lido com `gh pr checks 1784`: só `bateria` segue pendente, à espera do parecer.

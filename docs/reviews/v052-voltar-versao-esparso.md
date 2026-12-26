---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, volta de versão com checkout esparso (PR 1784, E900.378)

Delta lido: `de5712205584f68826d7d298424fc34aede99d06..e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121`, só código, testes, specs e fragmento. O que o parecer anterior aprovou segue valendo.

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:87 · o filtro novo encobre a guarda da linha 49: o teste dela (tests/test_atualizar_grava_git_neutro.py:511) passa sem ela, o mutante sobrevive e o job da spec v049 está vermelho. Afirmar no teste que a mensagem não cita o `local.md` resolve
- A2 (recomendado) bin/forge-voltar-versao:57 · arquivo gravado no git com fim de linha do Windows e `core.autocrlf` ligado depois fica fora do registro, embora o conteúdo já estivesse no git; o script anterior o registrava. Comparar também o hash sem filtros deve resolver
- A3 (recomendado) tests/test_voltar_versao_esparso.py:197 · o teste do fim de linha gravado no git passa porque o `.forge/local` já teve a versão LF no preparo; não cobre o caso que a docstring descreve (A2). Use um arquivo que só existiu com CRLF
- A4 (recomendado) bin/forge-voltar-versao:91 · em clone raso sem o conteúdo de antes, a mensagem diz que ele nunca esteve no git, o que pode não ser verdade; dizer "não está no histórico desta cópia"

## Parecer
**Reprovado** pelo A1, que é só de teste e se corrige numa linha. No script, o delta faz o que o item pede; o único desvio achado é o A2, raro e avisado na mensagem.

afrouxamento real: não. Nenhuma regra, trava ou guarda do script sai em relação à `develop`; o registro ficou mais restrito. O que se perdeu foi a prova de uma guarda que continua no código (A1).

### O A1, reproduzido
Com a guarda da linha 49 desligada, em repositório de brinquedo:

| Texto do arquivo local | Registro | Mensagem | O teste de hoje acusa? |
|---|---|---|---|
| nunca esteve no git (o de hoje) | sem o arquivo local | cita o `local.md` | não |
| já esteve no git | com o arquivo local | não o cita | sim |

Com a guarda ligada, os dois casos registram certo e a mensagem não cita o `local.md`. Por isso a asserção sobre a mensagem basta, sem mudar o texto do arquivo, que precisa seguir diferente do guardado no ponto.

### Perguntas do brief
**A função nova é a forma mais simples e respeita os filtros?** É simples: dois comandos do git por arquivo e nenhum estado novo. Ela lê o conteúdo pelos filtros, e o caso comum (CRLF só no disco) registra certo. A exceção é o A2: o `git add` não converte o arquivo que já está com CRLF no índice, e o `hash-object` converte. Custo medido: 40 arquivos em 8,6 s num histórico de 9517 commits; aceitável para um comando raro.

**O preparo novo do teste esconde regressão?** O preparo em si, não. A atualização recusa mudança não salva, então o conteúdo guardado no ponto normalmente já esteve no git, e o preparo passou a refletir isso; as asserções são as mesmas. O que esconde regressão é a falta de uma asserção sobre a mensagem nova (A1).

**O limite do histórico do HEAD é aceitável?** Sim. O erro cai para o lado seguro: nada se perde, o arquivo fica no disco e é citado.

| Caso | Resultado |
|---|---|
| clone já raso quando a atualização foi feita nele | registra tudo |
| clone raso feito depois da atualização | nada registrado, os 3 arquivos citados, sai 0 |
| conteúdo que só existiu em outra branch | fora do registro e citado |
| atualização que entrou por commit de merge | registra tudo |

O script anterior registrava o segundo caso; o PR já declara a dependência do histórico local. Fica só o ajuste da mensagem (A4).

### Achados do parecer anterior
- Volta que deixava arquivo de fora sem avisar: resolvido, a mensagem agora cita os arquivos.
- Mensagem do `git add` com git 2.31 a 2.33: segue como recomendado, sem mudança no delta.

### Testes e CI
- `tests.test_voltar_versao_esparso` e `tests.test_atualizar_grava_git_neutro`: 41 testes, OK.
- CI do head `e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121`: vermelho no job de mutação de `tests/mutantes/v049-atualizar-grava-git-neutro-4.json`, com um mutante vivo em `bin/forge-voltar-versao:49`. A suíte (10 partes), a bateria, a instalação, a catraca e a mutação da spec v052 estão verdes.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-suite-em-partes
commit: e64c7ae7511a9054b26b36d9f4be5004f1c1942e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (suíte da release em 10 partes, PR 1684)

Etapa E1.3485, brief v049-tech-lead-1759, base bdc2e194. Primeira rodada, por quem não escreveu o código.

- ci: e64c7ae7511a9054b26b36d9f4be5004f1c1942e verde

## Parecer
Aprovado, sem achado. **Afrouxamento real: não.**

### Caminho em que o `release` seguiria sem a suíte verde
Procurei e não achei. Executei em bash o `run` do agregador `testes`, extraído do `release.yml` deste head, nas 750 combinações de resultado (árvore, partes e teto em success, failure, cancelled, skipped ou vazio; `provada` com 6 valores). Só dois casos publicam: árvore em success com `provada` igual a `true` e as duas pernas skipped; ou árvore, partes e teto em success. Lendo o grafo:
- **Parte vermelha ou cancelada:** o resultado da matriz deixa de ser success, o teto fica pulado pelo `needs` e o agregador reprova.
- **Parte pulada sem prova:** as pernas só pulam com `provada == 'true'`; pulo por outro motivo cai no ramo que exige success.
- **Parte sem artefato:** `if-no-files-found: error` derruba a parte; e o `--somar-pulados 10` reprova parte faltando, repetida ou de outro N.
- **Parte vermelha escondida pelo `tee`:** `set -o pipefail` está no passo; não há `continue-on-error` no arquivo, e um teste o proíbe.
- **Job da árvore em falha:** o agregador sai 1 na primeira guarda, mesmo com `provada` preenchido.
- **Agregador pulado ou run cancelado:** o `if` do `release` exige `needs.testes.result == 'success'` e `!cancelled()`.
- **Divisão incompleta:** o `suite-partes.py` confere por ID que as 10 partes cobrem o discover inteiro uma vez; a matriz de 1 a 10 é fixada por teste.

A dispensa pela prova da árvore já existia e não mudou: o mesmo script, o mesmo passo, a mesma regra de rc 0.

### Os três testes com valor trocado
1. `tests/test_ci_local.py` (`LeituraDosWorkflowsTest`): garantia **igual**. Segue exigindo a suíte pelo script do repositório e proibindo `unittest discover`. Sozinha, a linha nova prova o comando de uma parte, não as 10; a matriz completa é conferida em `test_partes_e_teto_iguais_aos_da_develop`, do mesmo PR.
2. `tests/test_forge.py` (`CI`): garantia **maior**. A lista de jobs segue fechada, agora com cinco; a proibição de escrita vale para os quatro fora do `release`; o agregador tem de ter `permissions: {}`; `needs: testes` e o único `write` do arquivo continuam; e o `release` também não pode rodar `suite-partes`.
3. `tests/test_suite_partes.py` (`FiacaoDoCI`): garantia **maior**. A condição da dispensa é a mesma, conferida nos dois jobs em vez de um passo; a ordem (prova antes da suíte), antes lida pela posição no texto, agora é o `needs`, conferido em `test_as_partes_e_o_teto_so_pulam_com_a_arvore_provada`; e ganhou a contagem do token (só na árvore e na publicação).

### Outros pontos
- **Permissões:** nenhuma ampliada. `actions: read` ficou só no job da árvore, e a suíte deixou de dividir o job com ele. O parecer de segurança é do `security-engineer`.
- **Passo de publicação:** "Tag e release" está idêntico ao da base.
- **Mutantes:** um por guarda, nos dois arquivos de `tests/mutantes/`; os dois jobs de mutação do CI estão verdes neste head. Rodei à mão só as classes tocadas: 52 testes, OK.
- **Prazo:** a parte mais lenta do CI deste PR levou 8m40s, contra o teto de 15 min.
- **Tamanho:** 117 linhas a mais no `release.yml`, dentro do H1, um comportamento só. O preparo repetido do `ci.yml` é preso por teste de igualdade, então não deriva calado.
- **Operação:** os artefatos duram 1 dia. Repetir só os jobs que falharam depois disso deixa o teto vermelho; aí se repete o run inteiro. Falha fechada, como na develop.

### O que só o próximo merge na main prova
- O `release` rodar com `partes` e `pulados` pulados na cadeia (árvore provada). A leitura da regra do `success()` implícito está certa e o `if` a contorna, mas nenhum run a exercitou neste workflow. Se estiver errada, a versão não sai; não sai sem suíte.
- As 10 partes, os artefatos e o teto no evento de push na `main` sem prova, e a duração real delas.
- O caminho sem prova só é exercitado se aquele merge chegar sem a prova da develop; com a prova, ele segue não provado.
- O run 51364193020 usa o `release.yml` do commit dele: repeti-lo não aproveita este conserto.

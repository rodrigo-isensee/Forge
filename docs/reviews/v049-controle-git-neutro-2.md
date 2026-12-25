---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: f011bd2bac8b864fccf5d937bf11164287c9b7fb
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.3959)

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:559 · Com filtro em qualquer config, até a global da máquina, todo o índice entra na conferência: um commit durante a suíte, que a develop aceita, reprova. Derruba `test_commit_no_meio_da_suite_nao_grava_carimbo` no CI. Incluir só arquivo com o atributo `filter`.
- A2 (recomendado) tests/test_controle_git_neutro.py:370 · Nenhum caso novo tem filtro definido na config sem arquivo que o use, e a base dos testes esconde a config de sistema (linha 55): por isso os 52 passam com o A1 presente. Somar esse caso, com commit durante a suíte.
- A3 (recomendado) scripts/suite-paralela.py:560 · Custo: com filtro só na config global, uma leitura na árvore do Forge (11061 arquivos) foi de 27 ms para 881 ms no mínimo, e a suíte faz duas. O PR só mede sem filtro. A correção do A1 resolve; medir de novo com filtro na config.
- A4 (recomendado) scripts/suite-paralela.py:559 · O texto do PR diz que no Forge só a primeira linha da tabela se aplica, por ele não versionar filtro. A condição olha a config, não os arquivos, e o commit durante a suíte não está na tabela. Acertar o texto com a correção.

## Sondas
- S1 · test_commit_no_meio_da_suite_nao_grava_carimbo com `filter.lfs` na config global do brinquedo · espera: código 0, como na develop · obtido: código 1, `o conteúdo mudou durante a suíte: novo.txt`
- S2 · commit de arquivo já versionado entre as duas leituras, com `filter.lfs` na config global · espera: nenhuma reprovação, como na develop · obtido: `o conteúdo mudou durante a suíte: KANBAN.md`

## Parecer
**Reprovado**, por um defeito provado (A1). O resto do desenho está certo e pode ficar.

**afrouxamento real: não.** Comparei a develop (`2ded76de5`) e este commit em 18 mudanças, cada uma com e sem filtro na config global (36 casos), em repositório de brinquedo: nenhuma que reprovava deixou de reprovar. As duas perdas apontadas no parecer de segurança do commit anterior (dentro do submódulo e arquivo com filtro) voltaram a reprovar. As diferenças achadas são todas para mais rígido: a pasta `.git` do submódulo apagada, que é aceitável, e o commit durante a suíte com filtro na config, que é o A1.

### A1: causa e correção
A linha 559 pergunta se existe alguma chave `filter.` na config vista pelo git, que soma a do sistema, a do usuário e a do repositório. Uma extensão comum do git, instalada na máquina, já a define, e o próprio `bin/forge-check` registra (docstring de `git_sem_filtros`) que o runner do CI a tem na config do sistema. Com ela, o retrato passa a ter todo arquivo do índice; o commit feito durante a suíte põe um caminho novo ou muda um conteúdo, o `git status` segue limpo nas duas leituras, e a conferência reprova.

A causa foi reproduzida pela S1: o mesmo teste passa neste commit sem o filtro e falha com ele, na mesma linha do CI (574); na develop, passa dos dois modos.

Sugestão: restringir a lista aos arquivos do índice que têm o atributo `filter`. O `git check-attr -z filter` responde pelo caminho protegido (conferi num arquivo). O teste que caiu está certo e não deve mudar.

### As perguntas do brief
- **Testes da develop:** repostos. O diff contra a develop em `tests/test_controle_git_neutro.py` só tira linhas da docstring do módulo e de um caso; nenhum teste sumiu, mudou de nome ou perdeu asserção, fora o caso abaixo.
- **`Falhas.test_suite_sem_o_modulo_reprova_e_nao_roda_o_git_cru` (linha 567), valor esperado trocado:** legítimo. Antes conferia `status_da_arvore` e montava à mão o estado; agora usa o que `estado_da_arvore` devolve de fato, com o mesmo código 1. A reprovação esperada, o reuso recusado e o programa que não roda seguem conferidos. Deixa de conferir só a lista vazia de submódulos, que não decide nada quando o código é 1.
- **O código cabe no que o PR promete?** Não de todo: o A1 é um efeito que o PR não declara.
- **Tamanho e clareza:** cerca de 80 linhas líquidas em `scripts/suite-paralela.py`, dentro do teto. A leitura do submódulo se paga, porque mantém a reprovação que a develop já dava sem abrir o repositório aninhado. A parte que não se paga como está é a leitura do índice inteiro.
- **Custo de uma leitura na árvore do Forge** (15 medidas, máquina carregada): develop 17 ms no mínimo e 31 ms de mediana; este commit, 27 e 88 ms; com filtro na config global, develop 16 e 34 ms, este commit 881 e 981 ms.
- **Mutantes que o autor não rodou:** os três arquivos `tests/mutantes/v049-controle-git-neutro-5.json`, `-6.json` e `-7.json` estão verdes na mutação do CI deste commit. Li à mão os cinco indicados (conteúdo mudado, leitura que falha, falha só na primeira leitura, mensagem única e status diferente): cada um troca a guarda que diz trocar e muda o resultado que o teste citado confere.

### CI deste commit
- `suíte (python 3.12, parte 2/10)`: vermelha pelo A1; é a única parte vermelha. A `bateria` está vermelha por consequência.
- `catraca`: a primeira rodada ficou vermelha só no passo que cede a vez a uma rodada mais nova, aberta pela edição do texto do PR; a mais nova está verde.

### Provas executadas
- `python3 -m unittest tests.test_controle_git_neutro`: 52 testes, OK.
- S1 e S2 e a comparação de 36 casos, em repositório temporário.

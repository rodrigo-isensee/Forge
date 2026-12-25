---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: f011bd2bac8b864fccf5d937bf11164287c9b7fb
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.3960)

## Gatilhos
Gatilhos: controle do Forge (`scripts/suite-paralela.py`, a conferência da árvore pela suíte).

## Conclusão
**Veredito: reprovado**, por um defeito provado que deixa o CI vermelho (A1).

**afrouxamento real: sim**, restrito a cinco casos de borda, todos em submódulo cujo estado do git não está onde o retrato o procura (A2). Fora deles, nada que a develop reprova deixou de reprovar. O Forge não tem submódulo, e nele a conferência não perde nada. Ainda assim, a frase do PR "nada do que reprovava antes deixou de reprovar" e a linha `Rótulo: sem afrouxamento real` não correspondem ao medido: ou o autor corrige os cinco, ou a perda vai à decisão do usuário (`R-CONFORMIDADE`, `R-DECISAO`).

**Objetivo do PR: cumprido no que medi.** Com programa inofensivo plantado como monitor, filtro ou gancho do índice, na cópia, no submódulo e no aninhado, a develop o executou em 14 casos e este commit em nenhum.

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:559 · Com qualquer filtro na config, mesmo sem arquivo que o use, todo o índice entra no retrato: commit durante a suíte, que a develop aceita, reprova. Reproduzido; derruba `test_commit_no_meio_da_suite_nao_grava_carimbo`. Incluir só arquivo com o atributo `filter`.
- A2 (recomendado) scripts/suite-paralela.py:496 · Afrouxamento residual: cinco mudanças no estado do git de um submódulo, fora do que `DO_GIT` lista, reprovavam na develop e aqui passam sem aviso (reproduzido). Ler também esses lugares ou reprovar quando existirem; senão, corrigir o texto e o rótulo do PR e levar ao usuário.

## Sondas
- S1 · test_commit_no_meio_da_suite_nao_grava_carimbo com `filter.lfs.clean` definido na config do brinquedo · espera: código 0, como na develop · obtido: código 1, `o conteúdo mudou durante a suíte: novo.txt`

## Detalhe dos achados
**A1.** Severidade baixa em segurança: erra para o lado rígido. Bloqueia por ser defeito provado, com teste da develop vermelho nos dois últimos commits de código. A linha 559 pergunta se existe alguma chave `filter.` na config que o git enxerga, que soma a do repositório, a do usuário e a do sistema. O mesmo teste passa neste commit sem o filtro e falha com ele; na develop passa dos dois modos. Que o runner do CI tenha um filtro na config do sistema é inferência, coerente com a falha na mesma linha do teste (574); não li a config dele. Correção: listar só os arquivos com o atributo, por exemplo `git ls-files -z -- . ":(exclude,attr:!filter)"`, que conferi num brinquedo. O teste que caiu está certo e não deve mudar. Esforço P. Dono: autor do PR.

**A2.** Severidade baixa. O retrato lê, de cada `.git` de submódulo, só os nomes da linha 496. Ficam fora: a pasta comum de uma worktree ligada, a config própria da worktree, a pasta de trabalho desviada pela config e os objetos do git. O reuso do resultado verde segue recusado em todos eles (`hash_da_arvore`). Alcance: só um repositório com submódulo de pasta cheia que tenha uma cópia do script. É recomendação, e não bloqueio, pelo mesmo critério da rodada anterior: volta ao autor e se resolve antes do merge. Esforço P. Dono: autor do PR.

## Base e head lado a lado
Medição: `estado_da_arvore` e `conferir_arvore` da develop (`2ded76de5`) e deste commit sobre a mesma mudança, em repositório de brinquedo. São 118 casos: 61 reprovam nos dois lados, 25 passam nos dois, 27 só reprovam aqui e 5 só reprovam na develop.

| Durante a suíte | Develop | Este commit |
|---|---|---|
| Repositório: editado, criado, apagado, modo, renomeado, posto no índice ou tirado dele, link trocado, config mudada, índice ilegível | reprova | reprova |
| Repositório: commit novo com a árvore limpa, sem filtro na config | passa | passa |
| O mesmo, com filtro na config | passa | **reprova (A1)** |
| Repositório: arquivo já listado e editado de novo | passa | reprova |
| Repositório: arquivo ignorado criado ou editado | passa | passa |
| Repositório: `assume-unchanged` ou `skip-worktree`, editado, sem filtro na config | passa | passa |
| Repositório: pasta sem leitura | passa | passa |
| Repositório: arquivo do índice sem leitura | reprova | reprova |
| Arquivo com filtro, data em dia ou vencida: editado, apagado ou posto no índice | reprova | reprova |
| Arquivo com filtro: mudança que o filtro anula | passa | reprova |
| Submódulo aberto e aninhado: editado, criado, apagado, modo, tirado do índice, commit novo, pasta apagada ou trocada por link | reprova | reprova |
| Submódulo aberto e aninhado: novo posto no índice, já sujo e editado de novo, `assume-unchanged` editado, pasta esvaziada ou sem leitura | passa | reprova |
| Submódulo aberto: ignorado criado, `ignore` na config, `gc` ou `status` que regrava o índice dele | passa | reprova |
| Submódulo não aberto: arquivo criado ou editado na pasta | passa | reprova |
| Submódulo não aberto: pasta apagada, ou submódulo aberto durante a suíte | reprova | reprova |
| Submódulo com estado do git fora do que o retrato lê (cinco casos) | reprova | **passa, sem aviso (A2)** |

Os casos de "sem leitura" foram medidos sem os privilégios de administrador, que ignoram a permissão.

O review deste mesmo commit concluiu `afrouxamento real: não` em 36 casos; os cinco do A2 não estão entre as mudanças que ele descreve. Nos casos em comum, os resultados batem.

## Achados da rodada anterior
- A1 (dentro do submódulo): corrigido. Editado, criado, apagado e tirado do índice reprovam, também no aninhado.
- A2 (arquivo com filtro e data vencida): corrigido, sem rodar o filtro. A forma da correção criou o A1 desta rodada.

## Teste com o valor esperado trocado
`Falhas.test_suite_sem_o_modulo_reprova_e_nao_roda_o_git_cru`: **a troca é legítima.** Antes o teste montava o estado à mão a partir de `status_da_arvore`; agora usa o que `estado_da_arvore` devolve, o caminho que a suíte percorre. Seguem conferidos o código 1, a saída vazia, a mesma mensagem de reprovação, o reuso recusado e o programa que não roda. Só a lista vazia de submódulos deixa de ser conferida, e ela não decide nada com código 1. É o único caso da develop com asserção trocada no arquivo.

## Provas executadas
- Delta lido: `7c21c1bf1..f011bd2ba`, no domínio só `scripts/suite-paralela.py`.
- `test_controle_git_neutro`, na minha cópia: 52 testes, OK. Eles passam com o A1 presente porque nenhum tem filtro na config sem arquivo que o use junto de um commit; vale somar esse caso.
- CI deste commit (run 51659831660): a parte 2/10 da suíte vermelha pelo A1 e a `bateria` por consequência; as outras nove partes e a mutação do diff verdes. A `catraca` mais nova está verde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Li o diff e não vi segredo; não rodei varredor de segredos.

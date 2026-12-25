---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: a7277c53cd462055b800f1581ee3f4a9f23473c5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.3964)

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:543 · Cinco mudanças durante a suíte no repositório de um submódulo reprovam na develop e aqui passam sem aviso (medido). A E1.3954 pede o PR sem afrouxar. critério mudou: a classe voltou depois da correção; a lista de nomes não a fecha.
- A2 (recomendado) scripts/suite-paralela.py:524 · Ler o submódulo com o `git status` protegido, rodado na pasta dele, dá o que a develop dá, sem rodar programa dele nos casos medidos, com cerca de um terço do código e um quinto do tempo. Depende de rever o "sem abrir o submódulo" da E1.3962.
- A3 (recomendado) scripts/suite-paralela.py:598 · Submódulo já ilegível para o git antes da suíte, e parado, reprova na develop e aqui passa (quatro formas medidas). O conteúdo dele segue comparado, mas o PR não declara a diferença. Reprovar ou declarar.
- A4 (recomendado) scripts/suite-paralela.py:585 · O texto do PR generaliza os 48 cenários: o rótulo `sem afrouxamento real` e a única lacuna declarada (config do sistema) não batem com o A1 e o A3. Filtro obrigatório que já falhava também passa a ser aceito. Acertar com a volta.

## Sondas
- S1 · submódulo com o `HEAD` ilegível antes da suíte, nada muda durante ela · espera: reprova, como na develop · obtido: nenhuma reprovação
- S2 · as cinco mudanças do A1, cada uma entre as duas leituras, em repositório de brinquedo · espera: reprova, como na develop · obtido: nenhuma reprovação nas cinco

## Parecer
**Reprovado**, por um requisito não cumprido e provado (A1). O bloqueante da rodada anterior está resolvido.

**afrouxamento real: sim**, restrito a repositório com submódulo e, num caso, a filtro obrigatório que já falhava. O Forge não tem nenhum dos dois: nele, nada que reprovava deixou de reprovar no que medi.

### Medição
`estado_da_arvore` e `conferir_arvore` da develop (`2ded76de5`) e deste commit sobre a mesma situação, em 35 casos de brinquedo:

| Grupo | Casos | Reprova na develop e passa aqui |
|---|---|---|
| Repositório e filtro de conteúdo | 10 | 1: filtro obrigatório que já falhava, árvore parada |
| Submódulo, mudança durante a suíte ou nenhuma | 19 | 5 (A1) |
| Submódulo já quebrado antes da suíte, parado | 6 | 5: quatro do A3 e o filtro obrigatório que já falhava |

O filtro obrigatório que falha é consequência direta do objetivo do PR (não rodar o programa): basta declarar. Os cinco casos do A1 foram detalhados ao Jarvis, para a volta.

### As perguntas do brief
1. **Bloqueante anterior:** resolvido. `test_commit_no_meio_da_suite_nao_grava_carimbo` passa, a parte 2/10 da suíte está verde, e só o arquivo com o atributo `filter` entra na lista (linha 600). Os casos novos cobrem o filtro na config do usuário e na do repositório.
2. **Tamanho e custo:** dentro do teto (132 linhas somadas e 10 tiradas), mas a parte do submódulo não se paga. Ela refaz à mão o que o git já sabe: pasta comum, objetos emprestados, índice dividido, config que cita config. É a terceira rodada com casos fora da lista. Medi a forma do A2, um protótipo de umas 35 linhas no lugar de cerca de 90: reprova os cinco do A1 e os quatro do A3, e o programa plantado como monitor, filtro ou gancho, no submódulo e no aninhado, não rodou em nenhum dos seis casos. Com o Forge como submódulo, uma leitura levou no mínimo 103 ms na develop, 1214 ms neste commit e 224 ms no protótipo. Ele deixa de reprovar o que a develop também aceita, como o arquivo ignorado criado no submódulo.
3. **Teste do atalho dividido:** certo. O git segue o atalho posto no lugar de um item do repositório dele; o sentido antigo, não contar, é que estava errado. O caso novo cobre índice, referências e objetos, e o objeto novo segue sem contar, em caso próprio.
4. **Provas da develop:** nenhuma perdeu caso. O diff do arquivo de testes contra a develop só troca a docstring do módulo e o caso `test_suite_sem_o_modulo_reprova_e_nao_roda_o_git_cru`, já julgado legítimo na rodada anterior.
5. **Specs `-8`, `-9` e `-10`:** concordo. São 42 mutantes, um por guarda, com o limite de 8 por arquivo. Se o A2 for aceito, boa parte deles sai junto com o código.
6. **Texto do PR:** afirma mais do que foi provado (A4). A tabela do que passa a reprovar não contradiz nada do que medi; a dos tempos sem submódulo não refiz.

### CI deste commit
As dez partes da suíte, a mutação das seis specs, a instalação e a `catraca` estão verdes; só a `bateria` espera o parecer.

- ci: a7277c53cd462055b800f1581ee3f4a9f23473c5 verde

### Provas executadas
- `tests.test_controle_git_neutro` e o caso do carimbo: 65 testes, OK.
- A comparação dos 35 casos, os seis de programa plantado contra o protótipo e as sete medidas de tempo de cada lado, em repositório temporário.
- Os mutantes não rodaram aqui: a prova é a mutação do CI.

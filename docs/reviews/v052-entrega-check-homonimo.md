---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-check-homonimo
commit: 9914c9ab48867217a6b628f3f2b9cfbeac3cf711
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, check homônimo na conferência da entrega (E900.1683, PR 2084)

Primeiro parecer publicado deste PR. Lido: o diff inteiro contra a base (`404b935623a3fad5ce39f5243adba62f98c0c325`), 3 commits e 7 arquivos, e, à parte, o que entrou depois de `ceded99737e90d1d4d2b6f08155fd39da6682619` (a docstring e o teste instável).

## Achados
- A1 (recomendado) tests/test_catraca.py:5120 · a docstring já diz o comportamento novo, mas o nome do teste segue `filtra_por_nome_em_qualquer_workflow`, o contrário do que ele prova agora. Renomear quando o arquivo for tocado de novo.

## Sondas
- S1 · os testes que o diff toca e os vizinhos da prova do CI, no head · espera: verdes · obtido: 114 testes, OK
- S2 · o módulo novo com o `bin/forge-check` da base · espera: reprova · obtido: 57 falhas e 1 erro em 6 testes; os homônimos sumiam da conta
- S3 · o teste do brief sem a troca da pasta do próprio teste · espera: só o caso novo cai · obtido: 1 falha em 11, `'-d2' unexpectedly found`
- S4 · a opção `-d2` ou `--d2` posta no comando do brief, com a pasta sorteada ignorada · espera: segue reprovando · obtido: reprova nos dois casos, afirmado pelo teste novo, verde em S1
- S5 · os pares `workflow/nome` lidos do PR 2084 · espera: batem com os da lista · obtido: `CI/bateria (pareceres)` e os dois status de espera, sem workflow, batem; `CI/bateria` e `Catraca/catraca` ainda não existiam no head
- S6 · `forge-mutante --cobertura` e `--conferir` com a base do PR · espera: rc=0 · obtido: rc=0 nos dois; a condição nova é coberta por M2, M3 e M4
- S7 · junção simulada com a `develop` em 2d0bb7b17a2ac7cd88b2e9ab47e59b11853c6637 · espera: sem conflito · obtido: sem conflito

## Parecer
**Aprovado**, sem bloqueante.

afrouxamento real: não. Em `checks_ruins`, a mudança só devolve checks à conta; o merge chama sem `fora` e não muda. A asserção invertida em `tests/test_catraca.py` passou a exigir a recusa. No teste do brief, só o caminho exato da pasta temporária sai do texto conferido.

- ci: 9914c9ab48867217a6b628f3f2b9cfbeac3cf711 verde

### Requisito
- Só o par `workflow/nome` de `PARES_FORA_DA_ENTREGA` sai da conta da entrega. O homônimo de outro workflow conta, e o de workflow não lido também.
- Nome novo em `FORA_DA_ENTREGA` sem o par correspondente segue contando, e `test_cada_nome_tem_um_par_e_o_workflow_existe` cobra que as duas listas andem juntas.

### Delta desde ceded9973
- Só dois arquivos de teste mudaram; nenhuma linha de `bin/`.
- A instabilidade vinha do nome sorteado da pasta do próprio teste, que podia conter `-d2`. O caso novo fixa esse nome e deixa de depender do sorteio.

### Mutantes e tamanho
- Os mutantes não foram executados aqui: a prova é o check de mutação do CI, verde no head.
- Condições do `bin/forge-check`, pela conta do `forge-mutante`: 4963 na base e 4965 no head, para o teto de 5000.

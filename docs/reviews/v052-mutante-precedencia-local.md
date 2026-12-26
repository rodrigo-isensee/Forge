---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-precedencia-local
commit: 6043f70577f8dfde5994b26fc5cc1a7b351167a2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, mutante da precedência da branch local (E900.189, PR 1760)

## Parecer
**Aprovado**, sem achados. O diff troca o `de` e o `para` de um mutante em `tests/mutantes/v052-arquivar-em-lote.json` (a guarda "a branch local vence a da origin", `bin/forge-check:9995`) e soma o fragmento de changelog.

afrouxamento real: não. Nenhum código, teste ou regra mudou em relação à develop, e o mutante novo exige mais do teste que o anterior.

- ci: 6043f70577f8dfde5994b26fc5cc1a7b351167a2 verde

### O `para` inverte a ordem, e nada mais?
Sim. O `de` aparece uma vez em `bin/forge-check`, e o `para` é igual ao `de` com as duas refs trocadas de lugar (comparado por script). Branch só local, só na origin ou sem ref dá a mesma resposta nas duas ordens; só muda a que tem as duas refs em commits diferentes.

### O mutante cai por causa da ordem?
Sim. Apliquei a troca da spec numa cópia de rascunho:
- o arquivo mutado compila;
- sem a troca, `test_mesma_resposta_do_rev_list_de_cada_branch` passa; com ela, cai com 4 falhas de asserção e nenhum erro;
- as 4 falhas são da mesma etapa, a da branch `melhoria/atras`, única do grafo com a local atrás da origin: o código mutado dá por conferidos commits que só a origin tem.

### A prova ficou mais forte?
Sim. O mutante anterior apagava a leitura da local, e bastava uma branch só local para derrubá-lo, sem provar a ordem. O novo só cai se o teste distinguir a ordem.

### A descrição do PR bate com o diff?
Sim: os arquivos, a troca e as 4 falhas conferem. A execução da ferramenta de mutação, que o corpo deixa para o CI, está verde lá.

### O que rodei
- O teste do mutante, com e sem a troca, no rascunho.
- Os checks do commit revisado: todos concluídos, verdes ou pulados por desenho, com a mutação desta spec entre os verdes. Suíte inteira e mutação: só no CI.

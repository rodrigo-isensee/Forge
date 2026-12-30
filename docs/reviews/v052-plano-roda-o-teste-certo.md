---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-plano-roda-o-teste-certo
commit: 395a35d81fde0cde82c42b9b9032413a4a5dd041
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2008 (E900.1093, parecer da E900.1120)

## Parecer
Aprovado, sem achados. Quem pede os testes de um dos arquivos dos cinco casos recebe também o teste que guarda a regra dele, e nenhum teste saiu nos planos comparados.

afrouxamento real: não. A mudança só acrescenta teste ao plano local. O diff dos dois arquivos sem regra continua pedindo a suíte completa, nenhum teste foi removido e o CI do PR segue rodando a suíte inteira.

### As perguntas do brief
**1. Algum teste sai do plano ou do corte?** Não, no que foi comparado. O script da base (1e35fd51) e o do commit revisado foram carregados sobre a mesma árvore, com cinco planos por conjunto: caminho pedido, diff, `--afetados`, corte e o plano efetivo do envio (com o teste de custo, o limite e o corte).
- 288 conjuntos de um arquivo: os três arquivos citados no item, todos os `.py` de subpasta de `tests/`, todo o `bin/`, `hooks/` e `scripts/`, e amostra das specs, dos testes da raiz, dos agentes e dos modelos. Nenhuma perda, e nenhum plano passou a ser cortado pelo limite.
- 135 pares, de 370 montados (o prazo da sonda acabou): um dos três arquivos do item junto com outro. Nenhuma perda e nenhuma mudança de corte.
- Os leitores do arquivo sem regra entram por último no corte, depois da regra do mapa e de quem declara o caminho, e por isso não tiram vaga.

**2. O mutante realinhado continua pegando a mesma falha?** Sim, os dois de `tests/mutantes/v049-afetados-varreduras.json`. O primeiro ainda faz o diff só de documentação trazer as varreduras. O segundo ainda deixa entrar a classe cujo módulo já está inteiro no plano. A guarda e os testes são os mesmos; só o trecho procurado acompanha a linha nova. A mutação dessa spec está verde no CI.

**3. Trazer a develop de hoje muda o patch?** Não. O `git merge-tree` com 5aaf8f11 sai sem conflito, e a develop não tocou nenhum dos cinco arquivos do PR desde a base.

### Provas
- `python3 -m unittest tests.test_plano_roda_o_teste_certo` na cópia de revisão: 8 testes, `OK`.
- `bin/forge-testes --listar` nos três arquivos do item: planos dirigidos, com os testes que o PR promete.
- Os leitores listados à mão batem com a busca do nome de cada arquivo nos testes. Se um deles for renomeado, o plano do caminho pedido cai na suíte completa (falha fechada).
- A suíte e a mutação não foram rodadas aqui: valem as do CI do commit revisado, com as duas specs do diff verdes.
- Checks do commit revisado: concluídos e verdes, fora o que espera o parecer. Os pulados são os jobs só do push na develop e a cobertura informativa.

### O que não foi verificado
- Os 235 pares restantes e as combinações de três ou mais arquivos.
- A contagem do PR de 5 testes que falham na base não foi repetida: um hook recusou o comando. A comparação acima mostra, na base, a falta dos testes de cada um dos cinco casos.

- ci: 395a35d81fde0cde82c42b9b9032413a4a5dd041 verde

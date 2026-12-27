---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-manifesto-nao-arquivo
commit: 2447657ed405ebfcea6eb8eadea3210c5e9eb7ca
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, manifesto que não é arquivo comum no vigia do CI (E900.467, PR 1813)

## Achados
- A1 (recomendado) tests/mutantes/v052-vigia-manifesto-nao-arquivo.json:11 · o mutante sem a conferência de tipo aponta só o teste do pipe, que cai pelo prazo de 15 s. Somar `test_pasta_no_lugar_do_manifesto_sai_erro`, que cai por asserção na mensagem com o mesmo mutante.

## Sondas

## Parecer
**Aprovado.** O pipe deixou de prender o vigia e o atalho quebrado deixou de passar por manifesto ausente. O achado é recomendado e não pede commit novo neste PR.

afrouxamento real: não. Nenhuma forma do manifesto que a develop recusava passou a ser aceita, e os dois casos de teste alterados seguem por igualdade exata, com o mesmo código 2.

- ci: 2447657ed405ebfcea6eb8eadea3210c5e9eb7ca verde

Run 51900528345, concluído com sucesso no commit revisado: as 10 partes da suíte, a instalação e a mutação da spec do diff.

### A conferência do tipo vem antes da leitura em todo caminho?
Sim. O vigia lê o manifesto em três pontos, todos depois da conferência:
- `defeito_do_manifesto` confere o tipo (`bin/forge-vigiar-ci:180`) antes de ler, e segue o atalho até o alvo;
- `piso_da_copia` só lê o JSON se não houve defeito (`:198`);
- o `e_o_forge` do `forge-check` só roda depois das duas anteriores.

Na mensagem de erro, a causa vem de uma nova chamada à mesma função, também com o tipo primeiro. Resta a troca do arquivo por um pipe entre a conferência e a leitura, que exige escrita na cópia naquele instante; não a exercitei.

### O mutante que tira a conferência de tipo, morto por erro do teste, prova a guarda?
Sim. O erro é o prazo do subprocesso do vigia estourado, que é o próprio defeito: a leitura do pipe não volta. Apliquei o mutante à mão numa cópia e rodei os 8 testes do módulo:

| Mudança no código | Caem pelo prazo | Caem por asserção |
|---|---|---|
| Sem a conferência de tipo | pipe; atalho para pipe | pasta; atalho para pasta; caminho com quebra de linha |
| Leitura antes da conferência | pipe; atalho para pipe | pasta; atalho para pasta; caminho com quebra de linha |

A segunda linha mostra que a ordem também está protegida. O A1 só torna a morte declarada mais rápida e mais clara.

### Alguma cópia que hoje passa deixa de passar?
Só a do atalho quebrado, que é a mudança pedida e está no corpo do PR. Comparei a resposta da base `527d3b81b` com a do head em 15 formas:

| Forma | Base | Head |
|---|---|---|
| Atalho quebrado no lugar do manifesto | segue sem o piso | erro |
| Pipe no lugar do manifesto | preso | erro |
| As outras 13 | igual | igual |

Entre as 13 estão o manifesto ausente, o do Forge, o de outro plugin e o atalho para arquivo comum. A pasta `.claude-plugin` que é atalho quebrado ou arquivo segue como manifesto ausente nas duas versões. O PR declara o caso do atalho, e a recomendação já está no parecer de segurança (A1 de lá).

### O que foi conferido
- `tests.test_vigiar_ci_manifesto` e `tests.test_vigiar_ci`: 70 testes verdes nesta cópia.
- A spec de mutantes não rodou aqui: a ferramenta recusou por falta de memória livre. Vale a rodada verde do CI; à mão, só as duas mudanças da tabela acima.
- Leitura: nomes, tamanho (48 linhas mexidas no `bin/`), um comportamento só e fragmento do changelog sem ressalva.

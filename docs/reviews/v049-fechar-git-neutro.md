---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: ef20a7dbcecf4fe1d72cfc675a7aa87a40cc606a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-fechar-git-neutro (E1.3942, PR 1721)

Revalidação pelo delta `955915b6..ef20a7db`: 12 mutantes novos em `tests/mutantes/v049-fechar-git-neutro-7.json`, `-8.json` e `-9.json`. Fora os pareceres, nada mais mudou; `bin/forge-fechar` é o mesmo já aprovado.

## Parecer
**Aprovado.** O item que o QA abriu, guardas em shell sem mutante, está atendido. Fica uma recomendação, que não bloqueia.

## Achados
- A5 (recomendado) bin/forge-fechar:215 · a guarda `|| repo_ok=""` ficou sem mutante com razão, mas a razão não está nas specs: declarar com o campo `equivalente` do forge-mutante e a justificativa.

## Conferência do delta
- **Cada mutante cai pelo motivo certo.** Li os 12 contra o teste que a spec cita: em todos, o teste tem uma asserção que a troca quebra, e é a do comportamento guardado. Em 11, a cópia que devia ser recusada passa ou perde a mensagem esperada. No outro, o da pasta de ganchos sem valor (linha 185), a cópia sem gancho, que devia seguir, é recusada.
- **Execução:** os jobs de mutação das três specs estão verdes no CI deste commit. Não apliquei os mutantes aqui; os 7 testes que eles citam passam no código sem troca (7 testes, OK).
- **Linha 215, equivalente: confirmado.** Se o `sed` não lê o arquivo, a saída é vazia e `repo_ok` já fica vazio sem o `|| repo_ok=""`. O código de erro também não muda o fluxo: as chamadas de `conferir_rede` e `conferir_envio` estão todas à esquerda de um `||`, onde o `set -e` não age. Sonda com arquivo inexistente: a função segue, com a variável vazia. Com ela vazia, nenhum destino casa e a conferência recusa.
- **Demais guardas mudadas no PR:** comparei as linhas do diff com as specs; não achei outra sem mutante.

## Respostas às perguntas do brief
- **A recusa vem antes de qualquer efeito, e a mensagem diz como corrigir?** Sim, como no parecer anterior: o script não mudou.
- **Afrouxamento real: não.** O delta só acrescenta provas; nenhum portão, check ou gancho muda.
- **Tamanho:** 150 linhas de código (`bin/forge-fechar` 119 mais 29, `bin/forge-testes` 1 mais 1), no teto e sem passar dele. O delta não soma linha de código.

## Achados anteriores
- A1 fechado na rodada anterior. A2 e A3, recomendados, estão fora desta entrega por decisão técnica registrada no pedido.

Suíte: CI do head verde, com as 10 partes e as 9 specs de mutação.
- ci: ef20a7dbcecf4fe1d72cfc675a7aa87a40cc606a verde

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-recusa
commit: 9156190062889b19edc192842ccc6fe6242703e3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052 (E900.839, PR 1967, texto da recusa na abertura do PR, head 91561900)

Gatilhos: controle do fluxo de PR (`bin/forge-abrir-pr`, conferência do diff contra o brief selado).

## Resumo
A recusa do teste que saiu ou mudou de nome ganha o remédio, e a lista de arquivos fora do UTF-8 diz quantos ficaram de fora. Só o texto muda. Aprovado, sem achado.

- afrouxamento real: não. A condição que decide a falta (`bin/forge-abrir-pr:252`) não está no diff; o remédio só é acrescentado ao texto de uma falta que já existe, e a falta de UTF-8 continua saindo com a lista cheia, cortada ou vazia.
- ci: 9156190062889b19edc192842ccc6fe6242703e3 verde

## Respostas do brief
1. **Nome hostil.** O nome só entra nas duas mensagens pelo `mostrar` (`bin/forge-abrir-pr:126` e `:251`), que escapa controle, formato, separador Unicode, byte fora do UTF-8 e crase. O texto novo é fixo, e o único valor novo é um número. Nenhuma linha forjada nas sondas.
2. **Nada recusado passa a ser aceito.** A função da base e a do head deram o mesmo número de faltas em todos os casos, e cada mensagem nova começa pela antiga, inteira.
3. **A mensagem não ensina a contornar.** Os dois caminhos que ela cita são os legítimos: devolver o teste ou pedir um brief selado que declare o nome. Ela não cita opção, variável nem edição do brief pelo autor. O oráculo mantém a mensagem própria.
4. **O remédio cai no caso certo.** Nas sondas ele nunca apareceu em teste presente no HEAD; o teste do diff cobre oráculo, pasta com nome de teste, outro arquivo e parecer, que não o ganham. Se a leitura do HEAD falha, o teste segue recusado: falha fechada, com o texto impreciso (por leitura do código).

## Provas
- Sonda diferencial da conferência do brief, em repositório descartável: 9 formas de caminho com 25 trechos de nome, 4 briefs, com e sem a raiz (1800 casos). Decisão diferente: 0. Mensagem com linha a mais ou caractere oculto: 0.
- Sonda diferencial da falta de UTF-8: 226 listas, de 0 a 112 arquivos. Decisão diferente: 0. Linha a mais ou caractere oculto: 0. A contagem dos que ficaram de fora bateu em todas.
- Teste do diff: `tests/test_abrir_pr_recusa.py`, 6 testes, OK.
- CI do head: suíte (10 partes), catraca e mutação da spec `tests/mutantes/v052-abrir-pr-recusa.json` verdes; só a `bateria` espera os pareceres. A suíte não foi rodada aqui.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das funções de escopo, sondas locais e os checks do PR 1967. Sem varredura de segredos nem de dependências: o diff não toca nenhuma das duas.

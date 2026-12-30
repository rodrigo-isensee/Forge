---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: f727c2269cea54839f508c284f82a42514be58e1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1206 (PR 2015, volta 1)

Aprovado. O bloqueante A1 está fechado, e o A2 está fechado no caso apontado. Nas sondas, nenhum caminho pulou a suíte com conteúdo não testado. Resta uma recomendação não explorável (A3).

Gatilhos: CI/CD (`.github/workflows/ci.yml`, `scripts/ci-reaproveita.py`).

- ci: f727c2269cea54839f508c284f82a42514be58e1 verde

## Achados
- A3 (recomendado) .github/workflows/ci.yml:337 · não explorável: a reprovação mais nova deixa de contar se a rodada seguinte só pulou a suíte, ou se é de tentativa anterior do próprio head. O conteúdo já passou na mesma base; só uma falha intermitente some. Reproduzido com API simulada.

## Sondas

## Detalhe dos achados
**A1 fechado.** `so_parecer` (`.github/workflows/ci.yml:298`) compara o merge de teste dos dois heads sobre a mesma develop. A S1 e a variante com a rodada anterior verde agora dão `provada=false`. Teste: `test_merge_de_teste_diferente_do_testado_roda_a_suite`. Conflito ou erro no cálculo roda a suíte.

**A2 fechado no caso apontado.** `sem_reprovada` (`.github/workflows/ci.yml:307`) recusa o verde quando um head mais novo tem parte ou teto em falha, prazo vencido ou cancelado, e também com resposta ilegível ou cortada. Teste: `test_rodada_reprovada_depois_da_prova_roda_a_suite`.

**A3, severidade informativa.**
- **Evidência:** dois casos deram `provada=true`. No primeiro, há um verde de fato, depois uma rodada reprovada e depois uma rodada que só pulou a suíte: as partes desta aparecem verdes e ela passa a servir de prova. No segundo, a reprovação é de tentativa anterior do próprio head, que a busca não consulta.
- **Por que não é explorável:** nos dois casos a suíte passou de fato naquele conteúdo, salvo parecer, e na mesma develop. Nenhum código sem teste entra. Quem poderia provocar o caso já tem escrita e já pode repetir uma rodada.
- **Correção opcional:** não aceitar como prova a rodada que só pulou a suíte, e incluir o próprio head na consulta de reprovações. Esforço P; dono: `devops-engineer`.

## Respostas às perguntas
1. **Algum caminho ainda pula a suíte com conteúdo não testado?** Não achei. Deram `provada=false`: código junto do parecer, código mudado e desfeito no meio, merge de teste diferente, outra base, rodada de fork, PR com outra base e nome de arquivo com quebra de linha.
2. **Limite declarado:** confirmado. A rodada mais nova aberta e sem reprovação não bloqueia (`provada=true`); com uma parte já reprovada, bloqueia. É aceitável, porque o verde usado é do mesmo conteúdo e da mesma develop.
3. **A recomendação do PR 2021 (ligar a rodada ao PR e à base) vale aqui?** Não é preciso. A base já é conferida pelo artefato que a própria rodada gravou (`.github/workflows/ci.yml:331`), e o conteúdo, pelo merge de teste. Uma rodada de outro PR só serve com o mesmo head e a mesma base, ou seja, com o mesmo conteúdo. Na junção, `scripts/arvore-testada.py`, que este PR não muda, já exige o número do PR, a base develop e a árvore selada.
4. **Permissões, token e comando:** sem mudança de permissão. Os valores novos em comando são commits vindos do git e números de rodada lidos da API, com o repositório conferido.

## Há afrouxamento real de controle?
afrouxamento real: sim. Uma rodada ainda aberta, ou de até 10 commits atrás, passa a valer como prova, e antes só valia a do envio anterior já encerrada. Risco em uma frase: uma falha que aparece só de vez em quando pode deixar de ser vista, porque o mesmo conteúdo não é testado de novo. Em troca, a comparação da base e do conteúdo ficou mais rígida. O rótulo segue necessário e é decisão do dono.

## Provas
- 15 sondas do passo `arvore`, em repositório descartável e com API simulada: 12 com o resultado seguro esperado, o limite declarado confirmado e as duas do A3.
- `tests.test_ci_workflow`: 91 testes, `OK`, na cópia de revisão.
- Suíte e mutação das quatro specs do diff: verdes no CI do commit revisado. Só `bateria (espera parecer)` e `catraca (espera rótulo)` estão pendentes.

## Riscos aceitos e ferramentas
Nenhum risco aceito por este parecer. Não verificado: a espera por rodada aberta no serviço real. Ferramentas: leitura do delta, as sondas e os testes acima. O corpo do PR registra que `actionlint` e `zizmor` faltam na estação.

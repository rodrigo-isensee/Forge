---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: c98e9b152537bbccc8c7aedd16a682aebb264570
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2021 (E900.1168, parecer da E900.1195)

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:81 · reproduzido: rodada reexecutada (`run_attempt` 2) e verde dá `ja_testada=true`, e a tentativa vermelha anterior não é vista. O comentário da linha 61 promete que vermelha nunca é passada por cima. Exija `.run_attempt == 1` ou ajuste o texto.
- A2 (recomendado) skills/ci-cd/ci-de-projeto-privado.md:5 · o guia diz que o `ci` aceita a suíte pulada só com "só documento", e a linha 3 diz que ela roda no push de `develop`, `homolog` e `main`. Com este PR há um segundo pulo, o da árvore já testada. Atualize as duas linhas.

## Parecer
Aprovado. No modelo dos projetos, a junção deixa de repetir a suíte só quando a árvore do commit é a que a suíte testou no PR, com as rodadas do head verdes. Em dúvida, a suíte roda. São 52 linhas novas num arquivo, dentro do teto. Os dois achados não seguram o merge.

afrouxamento real: não. Nenhum conteúdo chega à branch sem a suíte verde sobre a mesma árvore; o que sai é a segunda execução sobre conteúdo idêntico, que é o pedido do dono. O check `ci` segue exigido e recusa pulo sem prova. O que se perde é a chance de a segunda execução pegar falha que não vem do conteúdo (teste instável, serviço externo, data); o PR declara esse limite, e o A1 é um caso dele.

### Os pontos do brief
**1. Só pula com a árvore igual e todas as rodadas do head verdes?** Sim, com a ressalva do A1 sobre reexecução. O nome do passo leva a árvore lida no checkout antes da suíte, e o push a compara, por linha inteira, com a árvore do próprio commit. API sem resposta, lista vazia ou cheia, rodada em curso, PR de fork, PR de outra base, dois PRs e envio direto: a suíte roda.

**2. Os três testes com valor esperado trocado conferem o mesmo?** Sim. Um confere a condição da suíte por inteiro, agora com a segunda parte. Os outros dois usam o passo do agregador, que só mudou de nome; os casos e os resultados esperados são os de antes, e sem a saída nova o agregador responde como antes.

**3. Os dois defeitos achados no PR 2015 existem aqui?** Não.
- **Rodada vermelha intermediária:** com três rodadas no mesmo head (verde, vermelha, verde), a suíte roda. A consulta exige todas verdes e não procura em heads mais antigos.
- **Head no lugar do merge de teste:** com o head igual e a árvore testada diferente, a suíte roda. O head só serve para achar a rodada; o que se compara é a árvore do merge de teste.

**4. Por que o A1 não bloqueia?** Reexecutar roda o mesmo commit, então falha que vem do conteúdo volta a aparecer. O vermelho que vira verde é de instabilidade ou de infraestrutura, e o próprio check do PR já o aceita no merge.

### O que foi conferido
- **Testes:** `tests.test_modelo_ci` e `tests.test_modelo_sem_teste_repetido`, 49 verdes.
- **Mutantes à mão:** a spec troca de uma vez os quatro critérios do PR mesclado. Retirei um por um, e também o do job em sucesso e o da conclusão da rodada: os testes derrubaram os seis. Retirar `length > 0` não derruba teste, mas não muda o resultado: a lista vazia vira `null` e cai na conferência de número.
- **`gh` de verdade, só leitura:** o passo rodou sobre quatro junções da `develop` deste repositório. Achou o PR, o head e a rodada nas quatro e respondeu `false`, como esperado, porque o CI da fábrica não tem o passo da prova.
- **`shellcheck` do passo:** só o aviso informativo que o PR já cita.
- **CI do head:** suíte, mutação, instalação e catraca verdes.
- **Não verificado:** o fluxo inteiro de PR e push num repositório com o modelo, as permissões num repositório privado, `actionlint` e `zizmor` (não instalados).

- ci: c98e9b152537bbccc8c7aedd16a682aebb264570 verde

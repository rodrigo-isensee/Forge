---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: c98e9b152537bbccc8c7aedd16a682aebb264570
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1197 (PR 2021)

Aprovado, com uma recomendação de severidade baixa. Um PR de fork não faz a junção pular a suíte. Quem já tem escrita no repositório ainda pode levar a junção a aceitar uma prova que não é dela (A1).

Gatilhos: CI/CD (modelo de workflow dos projetos), permissões do token do workflow.

- ci: c98e9b152537bbccc8c7aedd16a682aebb264570 verde

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:81 · A rodada aceita é achada só pelo head: nada a liga ao PR mesclado nem à base dele. Pede escrita no repositório. Correção: aceitar só com uma única rodada no head e sem troca de base no PR; na dúvida, a suíte roda.

## Sondas

## Detalhe dos achados
**A1, severidade baixa.**
- **Evidência:** com duas rodadas verdes no mesmo head e só a mais nova com a árvore da junção, o passo respondeu `ja_testada=true`. Foi reproduzido com respostas de mentira da API, não num repositório real.
- **Quem e o que ganha:** só quem já tem escrita. O ganho é a junção sair verde sem a suíte ter rodado naquele conteúdo.
- **Por que é baixa:** o merge já aconteceu quando esse passo roda, e o check do PR já dependia da mesma confiança em quem escreve no repositório. O que se perde é a segunda conferência, a do push.
- **Correção mínima:** as duas condições do achado, juntas. Só a primeira não basta, porque trocar a base do PR não dispara rodada nova neste workflow (`ci.yml:12`). A primeira foi simulada e fez a suíte rodar no caso acima; a segunda não foi testada.
- **Esforço e dono:** P, `devops-engineer`.

## Perguntas do brief
1. **PR de fora?** Não faz pular. O PR precisa ter o head no próprio repositório (`ci.yml:78`); fork e fork apagado deram `false`. Uma rodada de fora à espera de aprovação no mesmo head também faz a suíte rodar, porque todas precisam estar verdes (`ci.yml:81`).
2. **Rodada forjada?** Sem escrita no repositório, não achei caminho. Com escrita, vale o A1. Mudar o workflow no próprio PR não traz ganho novo: a árvore mesclada leva a mesma mudança, visível no diff revisado.
3. **Permissões?** `actions: read` e `pull-requests: read` são só leitura e só no job `mudanca` (`ci.yml:30-33`). O token entra só no passo da prova, que só roda no push (`ci.yml:65-67`), e o checkout não guarda a credencial. O job não executa código do PR. Os jobs `suite` e `ci` não ganharam permissão.
4. **Dado de PR em comando?** Não achei injeção. Os valores chegam por `env`; o número, o head e a rodada passam por formato fechado antes do uso (`ci.yml:79-82`); o nome do passo só é comparado, por linha inteira e texto literal (`ci.yml:84`). Nomes e heads com substituição de comando, quebra de linha e parâmetro extra deram `false`, sem executar nada.
5. **Falha da API?** A suíte roda, e o check `ci` só aceita o pulo com a prova (`ci.yml:161-168`).

## Há afrouxamento real de controle?
afrouxamento real: sim. Na develop, o push da junção sempre roda a suíte quando há código; aqui, ele passa a confiar na prova do PR. Isso enfraquece a segunda conferência em dois pontos: o caso do A1 e a falha que depende de algo fora da árvore (serviço, data, versão sem trava), que o próprio PR declara como limite aceito. Corrigir o A1 fecha o primeiro; o segundo é próprio da mudança pedida. O corpo do PR diz "sem afrouxamento real (catraca)"; o rótulo é decisão do dono.

## Provas
- `tests/test_modelo_ci.py`: 35 testes, `OK`, na cópia de revisão.
- 14 sondas do passo da prova, com o apoio de `tests/test_modelo_sem_teste_repetido.py`: uma de controle, duas de fork, duas de rodadas no mesmo head, seis de nome de passo e três de head. Mais duas com a primeira condição da correção.
- Suíte e mutação: verdes no CI do commit revisado. Só `bateria (espera parecer)` está pendente.

## Riscos aceitos e ferramentas
Nenhum risco aceito por este parecer. Não verificado: o fluxo completo num repositório real com o modelo e as permissões novas em repositório privado. Lacuna: `actionlint`, `zizmor` e `gitleaks` não estão instalados na estação.

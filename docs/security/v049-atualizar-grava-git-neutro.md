---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 7973c21f7ab5dbb733df2e8e2a25b70412b47e58
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-atualizar-grava-git-neutro (PR 1738, E1.3950)

Os dois achados que reprovaram a rodada anterior estão corrigidos. O veredito segue reprovado por um defeito que a correção do A5 trouxe: num projeto que deixa a pasta `.forge` inteira fora do git, a volta feita depois de uma atualização interrompida deixou de concluir. Na base ela conclui.

afrouxamento real: não. O delta só acrescenta uma recusa, e nenhum teste, limiar ou mutante saiu.

## Gatilhos
Gatilhos: execução de comando do git em pasta de projeto, no fluxo de atualização.

## Achados
- A7 (bloqueante) bin/forge-voltar-versao:74 · reproduzido (S1, S2): o git add da pasta sai 1 quando o projeto ignora a `.forge` inteira, mesmo sem nada a registrar ou com tudo já no índice. A volta então falha; na S1, diz que restaurou arquivos sem ter restaurado, e a nova tentativa para na branch que ficou.

## Sondas
- S1 · `/.forge/` ignorada e não versionada, forge-upgrade sem migração para no meio, volta em seguida, duas vezes · espera: rc=0, "só o plugin voltou", como na base · obtido: rc=1 e "ficaram restaurados" com `.forge/versao` igual; na segunda, rc=1, "já existe"
- S2 · `.forge/` ignorada com três arquivos versionados à força, só o passo da volta · espera: rc=0 e o registro novo, como na base · obtido: rc=1, add=1, os três arquivos no índice e nenhum registro

## Detalhe dos achados
**Delta lido:** de 82bd37045 a 7973c21f7: `bin/forge-voltar-versao`, o teste, a spec `-3.json` e o fragmento do changelog.

**Achados anteriores:**
- **A1:** fechado, sem mudança no delta.
- **A4: fechado.** O teste agora confere que o arquivo filtrado chega à guarda, e a mutação da spec `-2.json` está verde no CI deste head.
- **A5: fechado para a falha de verdade.** Com a trava do índice, a volta avisa, sai com 1, não troca de branch e não marca o ponto de retorno. Teste e mutante próprios, verdes.
- **A2, A3 e A6: cortados** por decisão técnica (E1.3948).

**O estado depois do `git add` que falha:**
- Falha total (saída 128, por trava ou por repositório aninhado sem commit): não engana. O índice fica como estava, os arquivos ficam restaurados na branch nova, o ponto de retorno continua disponível e a mensagem diz a verdade.
- Saída 1 com os arquivos já no índice (S2): não há sucesso falso e nada se perde, mas o que faltava era só o commit, e a mensagem não diz isso.
- Saída 1 sem nada a registrar (S1): a mensagem engana. Nenhum arquivo foi restaurado, o `git status` não mostra nada e a pessoa fica numa branch vazia. O ponto de retorno continua aberto, e repetir o comando não o fecha.

**A7.** Severidade baixa: o plugin volta e nenhum conteúdo se perde. Bloqueia por ser defeito provado e regressão, e por cair no critério de reversão do próprio PR (a volta deixar de concluir). O review conferiu a mesma regra de ignorar, com o arquivo versionado e a regra posta depois da mescla; a S1 não precisa disso. As regras que o `forge-init` grava não são afetadas: com elas o `git add` sai 0.

Correção mínima: registrar pelo nome, com `git add -f`, só os arquivos do ponto de retorno que a volta de fato restaurou (o arquivo local que ela pula não pode entrar), não chamar o `git add` quando não há nenhum, e manter a conferência do código. Testada numa cópia de rascunho: a S1 e a S2 concluem como na base, e a volta comum também. Com teste dos dois casos e mutante. Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: leitura do delta; os dois módulos de teste do diff, 51 testes verdes aqui, no git 2.53.0; sondas em repositório de brinquedo, no head e na base f0b87856, com a troca do plugin simulada. CI do PR 1738 no head revisado: suíte verde nas 10 partes e mutação verde em todas as specs do diff. A mutação não foi rodada aqui.

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-automatica
commit: e47954c79f73ad8f4cb3c36adcc603639afe8172
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, junção automática na develop (PR 2034, E900.1312)

Reprovado por dois bloqueantes: o CI do head está vermelho num teste que o próprio diff quebra, e a releitura dos pareceres deixou de olhar o de devops. As demais recusas pedidas seguram.

- ci: e47954c79f73ad8f4cb3c36adcc603639afe8172 vermelho (suíte parte 1/10 e `bateria`)
- afrouxamento real: não, com a ferramenta desligada; ligada sem corrigir o A2, a conferência do parecer de devops fica menor que a da develop.

## Gatilhos
Gatilhos: controles do Forge

## Achados
- A1 (bloqueante) bin/forge-testes:309 · CI vermelho no head: os dois módulos novos na regra do forge-fechar tiram o test_fechar_ensaio_igual do corte local, e o test_plano_roda_o_teste_certo falha (reproduzido; na base passa). Correção: manter os dois do teste dentro do limite do corte
- A2 (bloqueante) bin/forge-fechar:3169 · RB3 pede também o parecer-devops quando exigido; o diff trocou a comparação de todo parecer-* por três contextos fixos, e o reprovado de devops não para mais (reproduzido; a base para). Correção: parar se qualquer parecer-* da conta dona tiver o mais novo fora de aprovado
- A3 (recomendado) bin/forge-fechar:2225 · o botão aceita link simbólico e ignora byte nulo no texto (reproduzido); o esperado é contar como desligado. Correção: exigir arquivo comum, sem link, do próprio usuário, com o conteúdo exato
- A4 (recomendado) bin/forge-fechar:2001 · a develop que anda durante a espera do passo 6 não passa de novo pelas guardas de arquivo em comum (2b) nem de CI verde (6b), RB7 (reproduzido; igual na base). Correção: no --disparo, repetir as duas logo antes da junção
- A5 (recomendado) bin/forge-fechar:3549 · com o registro impossível de gravar, a junção acontece e só sai um aviso (reproduzido), contra o RB11 (uma linha por junção). Correção: provar antes da junção que o registro se grava, e parar se não
- A6 (recomendado) bin/forge-fechar:3267 · desligada e sem PR aberto, a opção abre o PR no passo 3 antes de ler o botão (reproduzido; igual na base). Correção: ler o botão também no início, como o laço faz
- A7 (recomendado) bin/forge-fechar:3269 · a opção interna de repetição, dada à mão, pula a trava global do RB7 (reproduzido). Correção: só pular quando o processo pai é a rodada que tem a trava

## Sondas
- S1 · test_plano_roda_o_teste_certo, teste da trava por PR que não tira do corte quem declara o fechar · espera: passa, como na base · obtido: falha, sem test_fechar_ensaio_igual no corte
- S2 · --disparo com o parecer-devops da conta dona passando a reprovado depois da elegibilidade · espera: código 1 e nenhuma junção, como na base · obtido: código 3 e uma junção

## Detalhe dos achados
Sondas com servidor e `gh` falsos, em pasta de teste, com o script deste head e o da base `01d3db6d1c4901a9d2d702d1fcd9833e11b581e0`.

- **A1:** integridade do portão, não ataque. O CI acusa ainda `tests/test_forge_git.py:351` (pasta neutra), que aqui passa sozinho; a causa não foi provada, e a nova rodada tem de sair verde nos dois. Esforço P, dono `devops-engineer`.
- **A2:** severidade média, só com a ferramenta ligada e em entrega que exige devops. Esforço P, com teste e mutante, dono `devops-engineer`.
- **A3 a A7:** severidade baixa. Quem alcança o A3 já pode gravar o arquivo do botão, por isso é recomendação. Sem permissão de leitura conta como desligado para usuário comum, mas não para o administrador da máquina, que lê o arquivo assim mesmo. Esforço P, dono `devops-engineer`.

O que segurou, sem junção: parecer ausente, velho, de outro head ou de outra conta; rótulo ou item marcado; rascunho, fork e bot; arquivo do portão; check vermelho, pendente ou ausente; develop vermelha no passo 6b; botão ausente, vazio ou com outro texto; botão apagado durante a espera. O envio no meio para na releitura do head, e na última janela a junção vai presa ao head conferido (`bin/forge-fechar:1719`), que o servidor recusa se mudou. O registro não leva texto do PR, e um título com linha falsa não entra nele.

Base que andou antes, sem arquivo em comum: a da develop parava no RB6 e esta junta, com o CI feito sobre a base anterior; o CI da develop confere depois. É o desenho descrito no documento do fechamento e só vale ligada.

**RB10 e RB11:** podem ficar para o próximo corte, porque desligada a ferramenta não junta nada e nada a chama. São condição para ligar, não melhoria: hoje o botão está ao alcance de quem roda a ferramenta. O rótulo `afrouxa-regra` não é preciso neste PR; é preciso no que ligar o chamador.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O log completo do CI não foi lido (destino de rede não liberado); valeram as anotações da rodada. Nenhum workflow mudou.

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 82bd37045d4469d3674f55b0235479c8157907a7
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-atualizar-grava-git-neutro (PR 1738, E1.3945)

O defeito que reprovou a rodada anterior está corrigido. O veredito segue reprovado por dois motivos: uma spec de mutação do diff está vermelha no CI deste head, e a volta de atualização já mesclada pode dizer que terminou bem quando o registro dos arquivos falhou.

afrouxamento real: não. A volta aceita um caso a mais, o submódulo registrado que só está em outro commit, que é o que o A1 pedia. As outras recusas continuam, e a falha de leitura passa a parar a volta. Nenhum teste ou limiar sai.

## Gatilhos
Gatilhos: execução de comando do git em pasta de projeto, no fluxo de atualização.

## Achados
- A4 (bloqueante) tests/mutantes/v049-atualizar-grava-git-neutro-2.json:1 · visto no CI: o job de mutação desta spec falhou no head revisado, no passo em que mutante sobrevivente reprova (saída 1). As outras specs do diff passaram. Falta a prova de ao menos uma das oito guardas da leitura da volta.
- A5 (bloqueante) bin/forge-voltar-versao:74 · reproduzido (S1): o código do git add (:73) não é conferido. Se ele falha, o índice fica igual e a volta conclui com sucesso, diz que os arquivos já estavam como antes e os deixa mudados na develop, sem registro. Na base, a mesma falha era avisada.
- A2 (recomendado) bin/forge-atualizar:519 · da rodada anterior, em aberto: o aviso do forge-upgrade sobre submódulo em outro commit não chega a quem usa o forge atualizar.
- A3 (recomendado) bin/forge-upgrade:45 · não explorável: da rodada anterior, em aberto: ler em bytes os nomes do índice, como faz o forge_versoes.

## Sondas
- S1 · atualização mesclada na develop, trava do índice presente só durante o `git add` da volta · espera: rc=1 e "Não consegui registrar a volta", como na base · obtido: rc=0, "já estão como eram antes", develop com `.forge/versao` mudado e sem registro

## Detalhe dos achados
**Delta lido:** de 69054f293 a 82bd37045, `bin/forge-voltar-versao`, `bin/forge_versoes.py`, o teste e as duas specs novas.

**A1 da rodada anterior: fechado.** O upgrade seguido da volta conclui com o submódulo em outro commit, e a pasta dele não é tocada (`tests/test_atualizar_grava_git_neutro.py`, classe `Voltar`). Seguem recusados, por teste do PR ou por sonda minha:
- arquivo mudado, apagado ou novo, e arquivo novo já no índice;
- submódulo mudado por dentro, também com a config que manda ignorar essa mudança, e submódulo já no índice ou retirado dele;
- repositório aninhado não registrado e submódulo de submódulo em outro commit;
- falha de leitura, que antes passava por árvore limpa.

**Leitura dos arquivos do projeto na volta: aceitável.** O `git status` comum continua usando o filtro que o próprio projeto configurou, como na base, e deixa de entrar nos submódulos. Não piora nada. O corpo do PR não promete o contrário, mas também não conta que o filtro do projeto segue valendo nessa leitura: cabe uma linha em "Mudança de comportamento".

**Trocas de branch com `-q`: sem perda.** A saída do git nessas trocas já era capturada e só aparece quando a troca falha; os erros continuam aparecendo. Com a branch de antes sem o submódulo, a pasta dele fica inteira (sonda).

**Decisão só pelo índice: certa para o submódulo, incompleta para a falha.** Com submódulo em outro commit, ela evita um registro vazio. O caso que falta é o A5.

**A4.** Severidade média: é a prova da guarda que decide se a volta pode seguir. Correção mínima: ver na saída do job qual mutante sobreviveu e ajustar o teste, ou a spec, para que ele morra na versão do git do CI. Esforço P. Dono: tech-lead.

**A5.** Severidade baixa: nenhum conteúdo se perde, mas a falha fica calada, e o ponto de retorno é marcado como usado. Correção mínima: conferir o código do `git add` e, se falhar, avisar e sair com 1, sem trocar de branch nem apagar a nova; com teste. Esforço P. Dono: tech-lead.

**A2 e A3.** Sem mudança no delta. Severidade baixa e informativa. Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: leitura do delta; os dois módulos de teste do diff, 50 testes verdes aqui, no git 2.53.0; sete sondas em repositório de brinquedo, no head e na base f0b87856. CI do PR 1738 no head revisado: suíte verde nas 10 partes, mutação vermelha só na spec do A4. A mutação não foi rodada aqui.

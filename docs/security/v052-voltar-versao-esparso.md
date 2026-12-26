---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, volta de versão com checkout esparso (E900.377, PR 1784)

**Veredito:** reprovado: o A1 está fechado só em parte, com resto reproduzido, e a mutação do CI está vermelha (A3). **Afrouxamento real: não:** nenhuma regra nem guarda do script saiu; o A3 é um teste que deixou de provar uma guarda que continua no código.

Gatilhos: nenhum da lista da R-SEGURANCA. O bloqueio é por defeito provado (R-REVIEW).

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:57 · fechado em parte: a comparação aceita qualquer conteúdo que o caminho já teve, e não só o de antes da atualização; com o esparso ligado, num caso reproduzido, arquivo escondido entra no registro sem aviso; na develop, a volta parava
- A3 (bloqueante) bin/forge-voltar-versao:49 · mutação vermelha no CI: sobreviveu o mutante da guarda "o arquivo local que a volta pula não entra no registro", de `tests/mutantes/v049-atualizar-grava-git-neutro-4.json`; o teste dela precisa voltar a prová-la

## Sondas

## Delta lido
`de5712205584f68826d7d298424fc34aede99d06..e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121`; no domínio, só `bin/forge-voltar-versao`. O que o parecer anterior aprovou segue valendo.

- **A1, aberto em parte.** O conteúdo que nunca esteve no git agora fica fora do registro e é citado, dentro e fora do cone; os casos da rodada anterior foram refeitos e passam. Resta o do achado acima, reproduzido dentro e fora do cone. Não há exposição de conteúdo novo: o que entra já estava na história do projeto. O dano é registrar, em nome da volta, um conteúdo que não é o de antes da atualização.
- **A2, atendido.** A mensagem cita cada arquivo deixado de fora, com ou sem registro feito, e deixa de dizer que tudo está como antes.

**Correção mínima do A1:** comparar com o conteúdo do caminho no commit de antes da atualização, que o ponto de retorno já guarda (`head_antes`), em vez da história inteira; o que diferir fica de fora e é citado. Com teste do caso, dentro e fora do cone. Esforço P, dono `devops-engineer`. A correção é proposta, não foi testada aqui.

**Correção mínima do A3:** ajustar o teste da guarda para que só ela barre o arquivo, e não também a comparação nova. Esforço P, dono `devops-engineer`.

## Outras variações conferidas
Em repositório de brinquedo, no git 2.53, com o script do head e o da base `e564fef2ee0e324383bde61a8c97f8f2872ad94c`: outro modo de esconder arquivo, atalho no lugar do arquivo e arquivo que a atualização apagou não levaram conteúdo da pessoa ao registro. Opções de exibição do histórico na config do projeto não abriram a comparação: no máximo deixam arquivo de fora, citado.

## CI e testes
No head revisado, a mutação da spec citada no A3 terminou vermelha e a da spec deste item, verde. Aqui rodaram só `tests/test_voltar_versao_esparso.py` e `tests/test_atualizar_grava_git_neutro.py`: 41 testes, verdes. Nenhum cobre o resto do A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais. O comportamento em git anterior ao 2.53 não foi reproduzido.

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: 991f980e8566c10652a4a89525d416155c650a4d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, volta de versão com checkout esparso (E900.401, PR 1784)

**Veredito:** aprovado: os dois bloqueantes da rodada anterior estão fechados e o delta não trouxe achado novo. **Afrouxamento real: não:** em relação à `develop`, o registro da volta ficou mais restrito, e nenhuma regra, guarda ou asserção de teste saiu.

Gatilhos: nenhum da lista da R-SEGURANCA.

## Achados

## Sondas

## Delta lido
`e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121..991f980e8566c10652a4a89525d416155c650a4d` (E900.395 e E900.399); no domínio, só `bin/forge-voltar-versao`. O que os pareceres anteriores aprovaram segue valendo e não foi refeito.

- **A1, fechado.** `bin/forge-voltar-versao:52` compara o conteúdo restaurado com o do commit de antes da atualização, e não mais com a história inteira. Os casos reproduzidos na rodada anterior, dentro e fora do cone, foram refeitos: o arquivo fica fora do registro e é citado. Os testes novos cobrem os dois.
- **A3, fechado.** O teste da guarda do arquivo local que a volta pula voltou a prová-la: a spec `tests/mutantes/v049-atualizar-grava-git-neutro-4.json` terminou verde no CI do head revisado.

## Respostas do brief
- **Entra algo que a pessoa não queria?** Não, nos casos exercitados: só passa o conteúdo igual ao do commit de antes, lido pelos filtros do git ou byte a byte.
- **Fica algo de fora sem avisar?** Não: todo arquivo que a comparação ou a marca do git deixa de fora é citado. Ponto de retorno sem o commit de antes, com ele vazio ou com um que o git não acha deixa tudo de fora, citado, em vez de aprovar por falta de informação.
- **A mensagem diz o que aconteceu com o arquivo?** Sim: em cada caso com arquivo citado, o conteúdo no disco era o da cópia de antes da atualização, como a mensagem diz. Ela já não afirma que nada mudou no arquivo.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e as três specs de mutação do diff terminaram verdes. Aqui rodaram só `tests/test_voltar_versao_esparso.py` e `tests/test_atualizar_grava_git_neutro.py`: 46 testes, verdes. As sondas próprias usaram repositório de brinquedo, no git local.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais. O comportamento em versões mais antigas do git não foi reproduzido.

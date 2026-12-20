# Feature flags — {{PROJETO}}

Inventário das flags vivas do projeto e a regra que o review lê (`docs/engineering/praticas.md`, linha "Flag com dono"). Flag é dívida com prazo: liga um comportamento sem novo deploy e sai quando o comportamento fica definitivo.

## Regra
- O padrão é **desligada**: sem configuração, o sistema se comporta como antes da flag.
- Toda avaliação passa um valor padrão e devolve esse valor padrão se a leitura falhar (arquivo ausente, chave desconhecida, valor inválido); a falha vai ao log, nunca derruba a requisição.
- O valor vem de configuração versionada no repositório ou de variável de ambiente lida na partida. O mecanismo de leitura é escolha da stack (`pronto.md` da stack); serviço de flag hospedado fica fora (custo e dado de usuário em terceiro), salvo ADR do projeto.
- A flag nasce com cartão de remoção no quadro e data de remoção no inventário abaixo.
- Teto de 10 flags vivas: acima disso, a nova só entra com outra saindo no mesmo PR.
- Flag com "remover até" vencida é achado `recomendado` do review.

## Tipos
- `release`: esconde trabalho incompleto já integrado; vida curta.
- `ops`: desliga uma parte cara ou instável em incidente.
- `experimento`: compara duas variantes por um período fechado.
- `permissão`: libera o comportamento só para um grupo; é avaliada no servidor e não substitui a autorização, que segue conferida em toda requisição.

## Inventário
| Chave | Tipo | Dono | Padrão | Criada em | Remover até | Cartão de remoção |
|---|---|---|---|---|---|---|
<!-- uma linha por flag viva; a que sai do código sai daqui no mesmo PR -->

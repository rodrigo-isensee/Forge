---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-le-protecoes
commit: b027a79a217535ced2096a86dae5e58cc7f63701
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, a junção automática lê as proteções da develop (E900.1446, PR 2050)

1.ª rodada (E900.1467). Diff lido inteiro: `5f60e66e79c07aea58cabb32b087ead044cbdf11..b027a79a217535ced2096a86dae5e58cc7f63701`, 5 arquivos, 24 linhas novas em `bin/forge-fechar`.

## Parecer
**Aprovado**, sem achados. Antes de juntar sozinho, o script confirma no servidor que a `develop` segue protegida e, na dúvida, recusa com o motivo.

afrouxamento real: não. O diff só acrescenta recusas ao `--disparo`; nenhuma regra, asserção ou guarda saiu, e as conferências antigas seguem no mesmo lugar.

- ci: b027a79a217535ced2096a86dae5e58cc7f63701 verde

Run 52992799248 concluído com sucesso: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes. Só a `bateria (espera parecer)` está pendente, à espera do parecer.

### O script lê o que promete e recusa na dúvida?
Sim.

| Leitura | Recusa quando |
|---|---|
| Regras da `develop` | A leitura falha ou vem com página cheia; um dos três checks do piso não é exigido |
| Cada ruleset que traz uma regra | A leitura falha; `bypass_actors` falta (diz a permissão que falta) ou não está vazio |
| Aplicativo de cada check exigido | A lista falha ou é menor que o total; o aplicativo não está fixado ou é outro; a execução mais nova não está verde; o check está ausente |

A execução pulada não conta, igual à conferência que já existia. Depois destas leituras o script ainda relê a ponta da `develop`, os pareceres e o botão, e o merge segue preso ao head.

### A junção à mão mudou?
Não. A função nova tem uma única chamada, dentro de `reler_no_merge`, que só roda com `--disparo`. O teste da junção à mão passa com as três respostas novas em falha.

Nada é ligado: o diff não cria o arquivo do botão, não mexe em workflow e não usa o merge automático do GitHub.

### Os testes antigos seguem provando a mesma coisa?
Sim, por leitura do `gh` falso e pela suíte verde no CI. Ele só ganhou resposta para as chamadas novas: as regras com `per_page=100`, os rulesets e a lista de checks que pede o aplicativo. As leituras antigas têm outra forma e caem nos mesmos ramos de antes, sem mudança.

Os testes antigos do `--disparo` que chegam à junção passam agora também pela conferência nova, com uma `develop` protegida por padrão. Esse padrão não esconde recusa antiga: a conferência nova só acrescenta paradas, com frase própria (RB10).

### O que foi conferido
- O módulo de teste novo: 17 testes verdes aqui.
- Os 15 mutantes declarados: job de mutação do CI verde, não refeitos aqui.
- As três leituras contra o servidor real, só leitura: três checks exigidos com o aplicativo 15368 fixado, dois rulesets com `bypass_actors` vazio e 27 de 27 checks lidos.
- A recusa por página cheia no `gh` real, com o limite baixado para 1: sai com código 1. Isso importa porque o teste usa o `jq`, não o filtro embutido do `gh`.

### Limites que ficam
O corpo do PR já os declara: o aplicativo é o mesmo para todos os workflows, há um intervalo curto entre a leitura e o merge, e a proteção clássica não conta. Este parecer não autoriza ligar a junção automática.

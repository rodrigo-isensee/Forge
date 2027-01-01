---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-le-protecoes
commit: b027a79a217535ced2096a86dae5e58cc7f63701
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, a junção automática lê as proteções da develop (PR 2050, E900.1469)

Aprovado, sem achado. Não encontrei caso em que o servidor deixa a develop sem os checks exigidos, no momento da leitura, e a ferramenta junta mesmo assim. A ferramenta segue desligada e nada a chama; este parecer não autoriza ligar.

- ci: b027a79a217535ced2096a86dae5e58cc7f63701 verde
- afrouxamento real: não. O diff só acrescenta paradas ao caminho automático. Nenhuma parada anterior sai, muda de condição ou passa a valer mais tarde, e a junção à mão não muda.

## Gatilhos
Gatilhos: controles do Forge

## Sondas
- S1 · regra herdada de organização, com o ruleset dela sem a lista `bypass_actors` · espera: para · obtido: código 1, sem junção
- S2 · nenhuma regra de ruleset, o retrato de uma develop só com a proteção clássica · espera: para · obtido: código 1, sem junção
- S3 · segunda regra que exige o mesmo check, sem aplicativo fixado e com outro aplicativo · espera: para · obtido: código 1 nas duas, sem junção
- S4 · execução mais nova do check na fila, e check que só tem execução pulada · espera: para · obtido: código 1 nos dois, sem junção
- S5 · check exigido com nome quase igual (espaço no fim) · espera: para · obtido: código 1, sem junção
- S6 · resposta de erro no lugar das regras, com código de sucesso · espera: para · obtido: código 1, sem junção
- S7 · quem passa por cima só por PR, e `bypass_actors` que não é lista · espera: para · obtido: código 1 nos dois, sem junção
- S8 · regra sem o número do ruleset · espera: para · obtido: no `gh` falso junta, porque ele responde à consulta sem número; no servidor real a mesma consulta dá 404, que o script trata como leitura que falhou
- S9 · legítimo: regra de organização com a lista vazia e o aplicativo certo · espera: junta no servidor falso · obtido: código 3 (limpeza pendente) e uma junção

## Detalhe dos achados
Sondas com o `gh` falso dos testes, HOME de teste e repositório local; nenhuma junção de verdade. No servidor, só leitura.

- **`bypass_actors` ausente:** `bin/forge-fechar:3198` separa lista vazia de lista ausente, e a ausente para, com a permissão que falta na mensagem. Qualquer entrada na lista para, em qualquer modo (`bin/forge-fechar:3199`).
- **Regra de organização:** a leitura das regras (`bin/forge-fechar:3191`) traz também as herdadas, e cada ruleset delas passa pela mesma conferência. Sem direito de ver a lista, para.
- **Proteção clássica:** ela não aparece nessa leitura. Sozinha, faz a ferramenta parar, o lado seguro. Junto com ruleset, só acrescenta exigência, que o servidor aplica. Hoje a develop não tem proteção clássica.
- **Mesmo nome em outro aplicativo:** `bin/forge-fechar:3205` para com qualquer execução de outro aplicativo, mais velha ou mais nova que a certa. Aplicativo não fixado na regra também para.
- **Leitura incompleta:** página cheia de regras, total de checks maior que o lido e falha de leitura param.

**Mudança entre a leitura e a junção:** resta uma janela curta entre `bin/forge-fechar:3229` e a junção, com as releituras da base, dos pareceres e do botão no meio. Aceitável, sem achado: só quem administra o repositório muda a regra nela; os checks do head já foram provados verdes, do aplicativo certo; e o servidor prende o head conferido. A leitura da base vem depois da nova, então a janela dela não cresceu.

**Servidor real:** o filtro do script, rodado só para leitura, devolve os três checks exigidos com o aplicativo 15368, lista vazia nos dois rulesets da develop e 26 de 26 checks do head lidos.

**Segredo e permissão:** nenhuma credencial vai para mensagem ou registro. O erro do `gh` é descartado, e as mensagens trazem só número de ruleset, de aplicativo, contagem e nome de check. Para ver `bypass_actors`, a credencial precisa de escrita na administração do repositório. A conta usada na máquina já a tem; o diff não pede permissão nova nem a leva ao CI.

**O que falta antes de o dono poder ligar**, tudo fora deste diff:
1. Tirar o botão do alcance dos agentes (resto do RB11).
2. Definir quem chama a opção; hoje nada chama.
3. Resolver o auto-merge do servidor, que a definição do RB10 pede desligado: o repositório está com `allow_auto_merge` ligado, e esta leitura não o confere. Desligá-lo é do dono.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados à mão: o módulo novo e o da junção automática, 94 testes verdes. O `tests/test_fechar.py`, em que o diff só muda o `gh` falso, e a mutação da spec do diff valem pelo CI verde. Nenhum workflow mudou.

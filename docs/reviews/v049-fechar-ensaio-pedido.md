---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ensaio-pedido
commit: 126f4b82d34b16ecd5db0294eefeb47a984258a0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, o ensaio do fechamento confere o pedido (PR 1906, E1.4292)

Lido: o diff `8ba91a4..126f4b8` (um commit, sete arquivos) e, para comparar, as buscas do pedido em `bin/forge-check`.

## Achados
- A1 (recomendado) bin/forge-testes:185 · Registro redundante: `usam_o_forge_check` já inclui o módulo sozinho. O que falta é o mapa de `bin/forge-fechar`, cujo `--listar` não aponta o módulo novo. `COBRE = ("bin/forge-fechar",)` no teste resolve os dois e dispensa esta linha.
- A2 (recomendado) bin/forge-fechar:2533 · A frase "(o arquivo do pedido não abre)" é buscada na saída inteira: pedido que existe, com um critério `C-n` que a cite, é recusado. Prender o ramo ao código de saída 2 evita isso, pois os critérios só são impressos com 0 ou 1.

## Sondas
- S1 · ensaio do pedido `real` com o item `- C-1: a mensagem (o arquivo do pedido não abre) aparece` · espera: rc=0, o pedido existe · obtido: rc=1, "não é um pedido que a rodada real acharia"

## Parecer

**Aprovado.** Nenhum bloqueante; os dois recomendados não devolvem a entrega.

**A busca é a do `forge-check`, sem cópia da regra.** `conferir_pedido_do_ensaio` chama `criterios`, que acha o arquivo por `caminho_do_pedido`, e `parecer pedido`, que usa `etapas_dos_briefs_da_branch` e `escolha_dos_briefs`. São as mesmas funções que `pedido_da_conferencia` usa no passo 1 real, e as duas chamadas recebem o `--raiz-pedidos`. O script guarda só a forma do id (sem barra) e a leitura de duas mensagens do `criterios`. A segunda parte é um acoplamento a texto, e dele sai o A2. Mensagem que mude recusa, não aceita.

**Rodada real, `--lote`, `--promover` e `--limpar` seguem iguais.** A única chamada da função está no bloco `seco = 1` da branch, depois das saídas (`exit 0`) dos ensaios de `--lote`, `--promover` e `--limpar`. O `--laco` e o `--corte` saem antes. Nenhuma linha executável fora desse bloco mudou.

**Os dois arquivos fora da lista do brief:**
- `docs/fechamento-integrador.md`: necessário e do mesmo comportamento. A frase dizia que o ensaio não executa o `forge-check`, o que deixou de ser verdade.
- `bin/forge-testes`: do mesmo item e inofensivo, mas não necessário. Sem a linha, o módulo continua no `FORGE_CHECK` (conferido numa cópia sem ela). Ver A1; a alternativa com `COBRE` foi conferida numa cópia temporária e o módulo passa a sair nas duas listas.

**Os dois limites do corpo do PR são aceitáveis:**
- Id de outro pedido que existe passa no ensaio (reproduzido: rc=0). Já passava antes, e a rodada real continua a conferir os pareceres e a conferência da entrega no passo 1. O item pedia recusar o nome errado ou inexistente.
- Item antigo que só aparece no `pedido:` dos pareceres é recusado no ensaio. O mesmo vale para `release-X.Y.Z` sem arquivo de pedido (reproduzido: rc=1). O erro cai para o lado seguro, só no ensaio, e a mensagem diz o motivo e o próximo passo. O fluxo da marca abre esse arquivo pela ferramenta.

**Soma de linhas:** 244 adicionadas e 4 removidas, igual no `git diff --numstat` e no PR. Código: 20 adicionadas e 2 removidas (`bin/forge-fechar` 19 e 1, `bin/forge-testes` 1 e 1), abaixo do teto de 150. O resto é teste (134 e 1), spec de mutantes (87), documentação (1 e 1) e fragmento (2).

**Testes.** `python3 -m unittest tests.test_fechar_dryrun_pedido`: 14 testes, OK. Eles usam o `forge-check` real e conferem que nada é escrito na recusa. Há oito mutantes declarados, um por guarda, e a mutação do diff está verde no CI. O `forge-check` falso de `tests/test_fechar.py` responde ao `criterios` sem o registrar; a leitura nova é provada no módulo novo.

- afrouxamento real: não

Motivo: o ensaio só ganha uma recusa, e nenhuma conferência da rodada real, da catraca ou do merge muda.

- ci: 126f4b82d34b16ecd5db0294eefeb47a984258a0 verde

Pelo `gh pr checks 1906`: tudo concluído e verde; pendente só `bateria (espera parecer)`, que espera este parecer.

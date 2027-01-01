---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-config-e-nome
commit: 755ce9a505b0bb4a9613860ac07a82ca5791e839
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052-copia-config-e-nome (PR 1984, E900.938)

Gatilhos: segredos e configuração (a leitura da config do principal decide se uma worktree pode sair)

- ci: 755ce9a505b0bb4a9613860ac07a82ca5791e839 verde

Lido: o diff inteiro de `d8b7d1c03..755ce9a50` e, em `bin/forge-copia`, todas as saídas do `limpar` e do `varrer`.

afrouxamento real: não. Todo valor de `extensions.worktreeConfig` que segurava a worktree continua segurando, e passam a segurar também os que o git lê como verdadeiro e os que ele não entende. O resto do diff só muda texto impresso.

## Achados

## Respostas do brief
- **A mudança só aperta? Sim, no que o git lê como configuração.** Comparei a função de antes e a de agora (`bin/forge-copia:2335`) em 152 configs geradas: 48 passaram a segurar e uma deixou de segurar. Essa uma é um falso alarme antigo: outra chave, cujo valor tem uma quebra de linha seguida do texto da opção. A leitura antiga, por linha, confundia o texto com a opção; o git responde que a chave não existe. Não há caminho de ataque: a opção não está ligada, e a config do principal é protegida da escrita do agente.
- **`include` e `includeIf` seguem segurando? Sim.** A conferência deles não mudou, e config ausente ou ilegível também segura.
- **Nome de pasta hostil forja linha ou veredito? Não.** O motivo passa pelo mapa `CONTROLES` (`bin/forge-copia:224`) na recusa (`:274`), nas três saídas do `apagar` (`:1811`, `:1814`, `:1817`) e na linha do `varrer` (`:2623`). As outras saídas do `limpar` e do `varrer` já escrevem o nome escapado, e o texto do erro do sistema traz o caminho escapado.
- **O mapa está completo? Sim.** Percorri todos os caracteres Unicode: nenhum que parta linha, seja de controle ou abra, feche ou force direção de texto fica fora dele.
- **A `lista` da recusa, que sai sem troca, abre brecha? Não.** Só a base de objetos a usa (`:2754`), e cada item já vem escapado de `dependentes` (`:2804`).

## Limite conhecido, sem achado
As marcas invisíveis que não partem linha nem forçam direção (U+200E, U+200F, U+061C, U+200B) saem como vieram no motivo. Elas não criam linha nem veredito.

## Provas e ferramentas
- CI do head: suíte (10 partes), mutação da spec do diff, instalação e catraca verdes; só `bateria (espera parecer)` pendente.
- Rodado aqui: `tests/test_forge_copia_varrer.py` (140 testes, OK) e a comparação acima, em pasta descartável, sem apagar cópia.
- Não rodado aqui: a suíte e os mutantes, que são os do CI.
- Riscos aceitos: nenhum.

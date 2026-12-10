---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 56beb4474495f64345fb23ad8b19098c573adc6a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1319, cartão A3), volta 5

Gatilhos: controle do Forge (`bin/forge-mutante --cobertura`, analisador de entrada que decide o rc da guarda sem mutante).

Delta lido (`forge-check parecer delta`, `dea12bd2..56beb447`): no domínio, só `bin/forge-mutante` (quantificadores possessivos em `CHAVE_DE_GUARDA`, a `TAG_OU_ANCORA_LARGA` e a 3.ª releitura do fluxo, a docstring). Os testes e os JSON de mutantes ficam fora do domínio. A rodada anterior fica no git.

- ci: PR 1319 no head 56beb447: a suíte (10 partes), a instalação, a catraca e as baterias estão verdes; só `bateria (espera parecer)` está pendente, à espera dos pareceres deste head

## Estado dos achados anteriores
- A8 (fechado) `bin/forge-mutante:800` usa `[ ]++` e `\S*+[ ]++`, a correção proposta. A S13 cai de 5,9 s para 0,002 s (20 mil espaços) e 0,009 s (100 mil). Outras formas também saem lineares, com no máximo 0,06 s para 100 mil repetições: `? !a !a ...`, `- - - ... ? x`, `{&a,&a,...`, `{ !a,&b ...`, `[ &a &a ...` e `{ ? &a &a ...`. O possessivo não muda o que casa: `\S` não lê espaço, e o que vem depois começa sem espaço ou aceita `[ ]*` vazio. O Python mínimo é 3.12 (README), que já aceita a sintaxe.
- A9 (fechado) a 3.ª releitura (`bin/forge-mutante:811` e `:836`) só soma um `or`, e por isso o rc só endurece. A S14 sai `[[1]]`. O fuzz de fluxo dá 0 perdas contra `127213e1` (3 sementes, 34 mil linhas aceitas) e 0 contra `dea12bd2`. O de várias linhas dá 0 fugas e 0 perdas contra `dea12bd2` e contra `127213e1` (11 mil casos), e o A7 não reabre. Os dois testes do delta passaram, rodados sozinhos.

Cartão já registrado, fora do delta e sem bloquear: `- {x !a,&b !a,b run: v}` escapa também em `127213e1`, de 2 a 4 linhas a cada 11 mil.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz análise estática e sondas na cópia própria, com o PyYAML que já estava instalado. A suíte inteira fica no CI. O validador de workflows e os varredores de segredo e de SAST não estão no PATH (lacuna), e nenhum deles se aplica a este delta.

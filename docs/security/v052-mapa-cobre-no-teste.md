---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: 9298dca1a85f7125e209786573641508f2846eec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, o módulo de teste declara em `COBRE` o que cobre, 3.ª rodada (E900.160, PR 1746)

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-testes`, que escolhe os testes do envio local).

## Achados

## Sondas

## Parecer
Aprovado, sem achado novo. O A3 está corrigido.

afrouxamento real: não. Comparado com a develop, nenhuma regra, teste ou guarda sai. O CI do PR segue rodando a suíte inteira.

**Delta lido:** `forge-check parecer delta`, de `abbcba502` a `9298dca1a`, mais o diff dos testes. Da develop `976351fa0`, que entrou pelo merge `411306254`, veio uma linha em `bin/forge-testes`: a regra do mapa para `scripts/anotar-motivo.py`. O resto é do commit `9298dca1a`.

**Achados anteriores:** A1 e A2 já estavam resolvidos; A3, resolvido agora.

**1. O A3 está corrigido?** Sim. `tests/test_mapa_calculado.py:207` monta o ambiente com `sem_git_herdado`, que tira as `GIT_*` herdadas e passa por `sem_manutencao`. A leitura estática, que era a sonda da rodada anterior, agora passa. Rodei também a classe `CobreNoCorte` com um repositório de brinquedo herdado pelo ambiente: os 5 testes passam e o repositório fica intacto.

**2. Com o ajuste do limite, algum teste que rodava deixa de rodar?** Contra a develop, não. Comparei develop, código anterior ao ajuste e head em 400 árvores de brinquedo sorteadas, com tamanhos perto do limite:
- **Contra a develop:** nenhum módulo perdido.
- **Contra o código anterior ao ajuste:** o corte agiu em 15 casos a menos e em nenhum a mais. Em 2 casos saiu do plano local um módulo, sempre o próprio de `COBRE` malformado: o plano sem ele passou a caber inteiro, com cerca de 1.000 testes que antes eram cortados. Esse módulo roda no CI, e a develop também não o rodava ali.

`limite_local` (`bin/forge-testes:951`) só soma ao limite, nunca tira, e o `corte_local` já deixava as varreduras fora da conta.

**3. O `COBRE` de um módulo segue sem tirar teste de outro?** Sim, no caso do A1: o malformado conta como quem declara, e quem já rodava fica. Nas mesmas 400 árvores, com declaração malformada, bem formada, as duas juntas e de outro caminho, o head não perdeu módulo contra a develop. A ressalva da rodada anterior não mudou: a declaração bem formada que passa do limite pesa como uma linha nova do mapa. Se ninguém declara um caminho do diff, o corte é o de sempre.

**4. Nada mais afrouxou?** Não. O resto do delta é texto de ajuda, testes novos e specs de mutante. As duas trocas de specs que já existiam só acompanham a linha nova, com a mesma guarda e o mesmo teste.

**Testes rodados aqui:** `tests.test_mapa_calculado`, `tests.test_afetados_catraca_custo`, `CobreDeclarado` e `LeituraEstatica`: 55 testes, OK.

**CI no head de código:** as 10 partes da suíte e as 6 specs de mutação do diff passaram. A catraca tem uma rodada antiga vermelha e a mais nova verde.

- ci: 9298dca1a85f7125e209786573641508f2846eec verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e sondas locais em pasta de brinquedo; nenhuma varredura externa.

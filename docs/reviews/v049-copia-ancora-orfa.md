---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-orfa
commit: 7275cc555fd34a274a8bf5abd1f1e935b93245cf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-copia-ancora-orfa (E1.3768, PR 1707, volta 1)

Delta lido: `fee165d2c56a998e778a0ca89f0b285bf0f7f4e1..7275cc555fd34a274a8bf5abd1f1e935b93245cf`.

## Para o dono
**afrouxamento real: não**

- **O parecer anterior estava errado neste ponto.** Ele viu que a chave já selada passava a aceitar conteúdo diferente e não contou isso como afrouxamento. A segurança e o QA contaram, com razão: a decisão D2 aceita esse risco só antes da primeira promoção.
- **O que mudou:** a âncora sem modelo só dá lugar a uma espera com a mesma árvore: caminho, tipo, modo, tamanho e sha256 ou alvo do link. Se difere ou não se lê, a espera é recusada e a âncora fica.
- **O que passa a promover e antes não passava:** só a mesma árvore, com outro mtime. O conteúdo da chave selada continua fixo.
- **Teste protegido:** `Promover.test_p2_7_ancora_existente_nao_e_trocada` voltou com o nome e o corpo da base. `tests/catraca.py` não acusa nada, e a `catraca` do CI está verde sem rótulo.

## Achados
- A1 (recomendado) bin/forge-copia:1007 · reproduzido: morte ou erro entre os dois últimos renames deixa o modelo com a âncora ANTIGA (mtime outro) e a .novo; a cópia recusa o modelo e a chave segue presa. A docstring diz "modelo sem âncora final". Corrigir o texto e pôr o limite no PR; na órfã, a âncora antes do modelo evitaria isso.
- A2 (recomendado) docs/arquitetura/copia-leve-disco.md:325 · "não troca: imutável" vale para o conteúdo, não mais para o arquivo da âncora: o mtime é renovado. Dizer isso ali e na linha 326, e no C9 (a fazer): a cópia feita antes da troca não bate por mtime e fica retida.

## O desenho novo
**É o certo.** A âncora nova entra por cima da antiga no último passo, e não há mais momento em que a chave perde a âncora.

- **Falha antes do rename da espera:** a âncora antiga fica, a `.novo` da rodada sai, e a rodada seguinte promove (`test_promocao_que_falha_deixa_a_ancora`).
- **Morte depois da `.novo`:** a âncora antiga fica, e a `.novo` prende a chave, como já acontecia na base. O PR a declara fora do escopo.
- **Falha entre os dois renames (A1):** falha para o lado seguro. Na sonda, a cópia nova recusou o modelo, avisou e instalou a própria; a espera seguinte saiu como repetida. Na base, a mesma interrupção também deixa a chave presa. A diferença é que agora sobra um modelo com âncora, e a limpeza futura do P2.8, que procura modelo sem âncora, não o reconheceria. Por isso não bloqueia, mas precisa estar escrito.
- **Troca da âncora depois da leitura:** a identidade é tomada antes de ler e conferida antes do rename da espera. O intervalo que resta está no corpo do PR, e a pasta das âncoras fica fora do alcance do agente.
- **Modelo que some ou aparece no meio:** recusa nos dois casos, com teste.

## A arquitetura segue verdadeira?
Sim, no que ela protege: o modelo alterado depois da âncora não chega à cópia sem aviso, e a chave selada não recebe outro conteúdo. O texto da linha 325 ficou impreciso (A2). O C9 ainda não existe no código, então nada quebra hoje. O documento fica na raiz dos pedidos, fora deste repositório, e por isso não segura o PR.

## Conferência
- **Achados anteriores:** o A1 da segurança e o do QA estão fechados (`conferir_orfa` compara antes; `test_chave_selada_nao_recebe_outro_conteudo` e `test_ancora_que_difere_em_qualquer_campo_recusa`). O A2 do QA está fechado (`test_novo_preso_deixa_a_ancora_e_o_seco_diz_igual`). O A1 do review perdeu o objeto: o corpo do PR agora diz o que vale para a chave selada.
- **`except` novo:** há um, em `conferir_orfa`, com três tipos. As specs têm um mutante para `OSError` e um só para os outros dois juntos. Rodei `ValueError` e `RecursionError` tirados um de cada vez, em cópia descartável: os dois morrem em `test_ancora_que_nao_se_le_recusa`. Sem lacuna.
- **Prévia igual à execução:** os testes comparam o texto dos dois modos em cada recusa.
- **Mutantes:** `forge-mutante --cobertura` dá as dez condições mudadas como cobertas; as seis specs do diff estão verdes no CI.
- **Testes à mão:** `AncoraOrfa`, `Promover` e `PorProjeto`, 47 testes, OK.
- **Corpo do PR:** diz o comportamento novo e os limites, menos o do A1.
- **Tamanho:** `bin/forge-copia` +47 −10 contra a base, um comportamento.

## Não verificado
A rodada real do `deps --selar` fora do sandbox: testes e sondas usam HOME e estado temporários.

## Parecer
**Aprovado.** Nenhum bloqueante; dois recomendados, só de texto e registro.

`gh pr checks 1707` no head: tudo verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.

- ci: 7275cc555fd34a274a8bf5abd1f1e935b93245cf verde

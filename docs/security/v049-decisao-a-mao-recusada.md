---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: fd516a36fdfd813906bc9773d368b90247da080d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Revalidação de segurança: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2792, volta 3)

Delta lido: `forge-check parecer delta` de `c35e4d78..fd516a36`. No domínio entra só `hooks/conformidade.py` (`pedido_por_outro_nome` e a condição de entrada de `acrescenta_decisao`). Fora do domínio, li o que a volta cita: os casos novos de `tests/test_decisao_a_mao_recusada.py` e a spec `tests/mutantes/v049-decisao-a-mao-recusada-7.json`. A rodada anterior (aprovada, head c35e4d78) está no git.

afrouxamento real: não

Gatilhos: controles-do-forge (`hooks/conformidade.py`: M1 de portão, DECISAO-A-MAO-RECUSADA-NA-HORA).

- ci: fd516a36fdfd813906bc9773d368b90247da080d verde

## Delta contra os achados anteriores
- A1 (recomendado, link simbólico pendente): fechado. `hooks/conformidade.py:1897` compara o realpath de cada `docs/pedidos/*.md` que é link com o `alvo`, sem depender de `os.stat(alvo)`. Pelo nome do pedido, o `alvo` já chega resolvido (`realpath_pela_pasta` resolve o último nome quando ele é link). Testes: `x1-pendente-pelo-nome-de-fora` e `x1b-pendente-pelo-nome-do-pedido`.
- A2 (recomendado, link duro que completa a frase): fechado. A busca do pedido por outro nome roda em toda escrita (`:1909`), não só quando a frase está na entrada. O `samestat` só roda quando `st_nlink > 1` (`:1900`). Teste: `x2-duro-completa-a-frase`.
- Novo no delta: a pasta `docs/pedidos` que é link (`:1894`). Ela aperta e não afrouxa: todo `.md` direto na pasta real conta como pedido.
- A condição perdeu o `FRASE_DO_DONO in entrada`. Com isso, o hook confere mais escritas e não libera nenhuma que antes recusava. Custo medido: cerca de 4 a 5 ms por Write/Edit com 616 pedidos na pasta de controle (sondas abaixo). Não há custo explorável.

## Sondas

## Detalhe dos achados
Sem achado novo. As sondas de revalidação ficam fora do bloco `## Sondas` porque nenhuma prova um bloqueante. Rodei `acrescenta_decisao` do head fd516a36 sobre pedidos sintéticos no scratchpad, com a linha de decisão dos testes:
- Y1: `src/a.md`→`b.md`, que ainda não existe, e `docs/pedidos/p.md`→`src/b.md`; Write da decisão em `src/a.md`. Esperado: True. Obtido: True.
- Y2: `docs/pedidos/p.md`→`src/m.md`→`b.md`, que ainda não existe; Write em `src/b.md`. Esperado: True. Obtido: True.
- Y3: `docs`→`outro`; Write em `outro/pedidos/p1.md`. Esperado: True. Obtido: True.
- Y4: `src/x`→`../docs/pedidos`; Write em `src/x/p1.md`. Esperado: True. Obtido: True.
- Y5: `src/q.md` é link duro de `docs/pedidos/p.md` e contém `DONOx`; Edit `DONOx`→`DONO`. Esperado: True. Obtido: True.
- L1 a L3: arquivo novo fora, link simbólico fora sem pedido e link duro sem pedido. Esperado: False. Obtido: False nos três.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte e mutação: CI do PR no head fd516a36 (run 50298513671), verde, com a instalação e as sete specs de mutação do item. Só faltam `bateria` e `catraca`, que esperam este parecer e o rótulo. Localmente, `tests.test_decisao_a_mao_recusada` passou (17 testes, OK), além das sondas acima. As ferramentas de varredura não estão no PATH. Isso não pesa aqui, porque o delta não tem workflow, dependência nem segredo.

---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-aberta
commit: 05bb94709795bf06fc1a6ebcdccc5b8d53243844
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (PR 1293, BRIEF-SELAR-CONFERE-PREMISSAS, E1.820)

Escopo: `237cbcad..05bb9470` (3 commits de código): `bin/forge-check` (`premissa_da_pergunta_aberta`, chamada em `avaliar_brief`), `tests/test_selo_e_entrega.py` (classe `SelarPerguntaAberta`, 3 testes), `tests/mutantes/v049-selar-premissa-aberta.json` (7 mutantes), fragmento de changelog. O head avançou só com pareceres (segurança, review); o código é o do `commit:`.

- ci: 05bb94709795bf06fc1a6ebcdccc5b8d53243844 verde

## Critério → teste → resultado
Não há `docs/ux` nem `CA-n` neste pedido de controle; as obrigações são as da etapa E1.820 (o `brief selar` recusa a etapa do `Cobre:` citada em pergunta ao dono aberta; `tipo=afrouxa-regra` só avisa).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pergunta aberta sobre a etapa reprova (rc 1, sem selo) | `test_pergunta_aberta_sobre_a_etapa_reprova` | pergunta aberta única | passou (cai na base) |
| `tipo=afrouxa-regra` só avisa (rc 0, prefixo `aviso:`) | `test_pergunta_de_afrouxa_regra_so_avisa` | tipo da pergunta | passou (cai na base) |
| Respondida, outra etapa e subetapa selam | `test_pergunta_respondida_ou_de_outra_etapa_sela` | E1.12 (prefixo), E1.1.3 (subetapa), respondida | passou (passa na base: teste negativo, ver abaixo) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 237cbcad --modulos tests.test_selo_e_entrega.SelarPerguntaAberta`:
```
vermelho: base=237cbcadf48e head=05bb94709795 módulos=test_selo_e_entrega.SelarPerguntaAberta (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-selar-premissa-aberta.md
...test_pergunta_aberta_sobre_a_etapa_reprova · H=ok · B=falha · prova (asserção)
...test_pergunta_de_afrouxa_regra_so_avisa · H=ok · B=falha · prova (asserção)
...test_pergunta_respondida_ou_de_outra_etapa_sela · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (asserção)=2
```
Divergência com o brief: dos 3 testes, 2 caem na base, não 3. O terceiro afirma ausência de recusa, e a base nunca recusa; é teste de falso positivo, não de regra nova. A obrigação dele fica provada pelos mutantes sobre a guarda da etapa e da subetapa, que o fazem cair (abaixo). Não bloqueia.

## Mutantes (`bin/forge-mutante tests/mutantes/v049-selar-premissa-aberta.json`)
```
forge-mutante: pedido=v049 rev=05bb94709795 spec=8aa077a3e1ff053eeecee92282edb5cc56c4a133e41857922e3b6f18c8e6dd99
morreu · bin/forge-check:10413
morreu · bin/forge-check:10418
morreu · bin/forge-check:10415
morreu · bin/forge-check:10420
morreu · bin/forge-check:10421
morreu · bin/forge-check:10422
morreu · bin/forge-check:10423
```
7 de 7 morreram, nenhum sobrevivente (saída sem ID curto, pela receita de envio).

`bin/forge-mutante --cobertura --base 237cbcad`: só linhas `coberta · … · declarado, não provado` (a prova é a rodada acima) e nenhuma guarda descoberta.

## Casos de borda (testes de sondagem em cópia, fora do repositório, `unittest`, 4 testes OK)
- Duas perguntas abertas sobre a mesma etapa: duas linhas `premissa:`, rc 1.
- Pergunta respondida e depois outra aberta sobre a mesma etapa (a decisão fecha a mais antiga): só a nova reprova, rc 1.
- `afrouxa-regra` junto de outra pergunta aberta comum: o aviso mais a recusa da comum, rc 1 (a comum não é suavizada).
- `E1.12` e `E1.1.3` abertas, `Cobre: E1.1`: nenhuma recusa, rc 0.
- Pergunta respondida: sela (coberto pelo teste 3).

"Várias perguntas" não tem teste na suíte do PR; o comportamento está correto e a guarda de etapa, que os mutantes cobrem, é a mesma por pergunta (laço sobre a lista).

## CI
`gh run list` do head 05bb9470: run `CI` 47852420639 concluído com sucesso (suíte partes 1 a 10, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação`, `teto de pulados`, `árvore já provada` verdes); `catraca` e `bateria` esperam parecer e rótulo e ficam fora da leitura. O descendente 3e8c6abf (só `docs/security/`) tinha o run 47855001461 em andamento na leitura, sem falha até então.

Sem bug aberto, sem achado.

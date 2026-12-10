---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-cgroup-sleep
commit: bd5af80011101118fb19dab01c04372d67164f71
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1384, teste da medida do cgroup, E1.1358)

1ª rodada, head bd5af800 (conserto de E1.1341). Li o diff inteiro contra a develop (base 75801b38): `tests/test_agentes_medida_cgroup.py` (+27/-2) e o fragmento `changelog.d/v049-teste-cgroup-sleep.md`. Nenhum arquivo de `hooks/`, `bin/`, `.github/`, `docs/regras/`, `tests/catraca.py` nem `tests/config.json` muda. CI do head pelo `gh pr checks 1384`: suíte 1 a 10, instalação, bateria (pareceres, passos, verificações longas, suíte verde), catraca e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: bd5af80011101118fb19dab01c04372d67164f71 verde

Teste que tira a dúvida, só o arquivo tocado: `python3 -m unittest tests.test_agentes_medida_cgroup`, 22 testes OK em 0,12 s.

## Gatilhos
Gatilhos: nenhum (só teste do hook `hooks/agentes.py`, sem mudança no hook)

## Achados

## Sondas

## Detalhe dos achados
**O conserto estreita a troca, não afrouxa o teste.** Antes, `mock.patch.object(agentes.time, "sleep")` trocava o `time.sleep` do módulo global, visto pelo processo inteiro do CI. Agora `tests/test_agentes_medida_cgroup.py:45-46` troca só o nome `time` dentro de `agentes` por `TempoSoDoAgentes` (`:18-27`), que expõe o `sleep` simulado e delega o resto (`time`, `monotonic`, `strftime`…) ao módulo real pelo `__getattr__`. O código medido (`hooks/agentes.py:154-166`) usa `time.time` e `time.sleep`: o primeiro segue real, como antes, e o segundo segue simulado, como antes; o comportamento observado pelo hook é o mesmo, e nenhum assert anterior mudou.

**O teste novo prova a regressão.** `:148-155` chama um `time.sleep(0)` real fora do módulo, antes e durante a medida, e exige uma só chamada no simulado; com a troca antiga, o primeiro `assert_not_called` falharia. Os mutantes de `tests/mutantes/v049-carga-sem-razao-acumulada.json` citam testes deste arquivo pelo nome, e nenhum nome mudou.

**Sem fronteira de confiança.** O arquivo só roda na suíte, com cgroup simulado em pasta temporária (`FORGE_CGROUP`); não lê dado de fora, não abre rede, não toca segredo nem dependência. Sem caminho de ataque, sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste do arquivo tocado e o `gh pr checks` do head. Faltam no PATH gitleaks e semgrep (lacuna); o delta não traz segredo, dependência nem workflow.

---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-mutantes-texto
commit: 979d14a1812d7a4d58d8682c40136e21bcf962a5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, o texto do time diz o que a ferramenta de mutação já cobra (E900.626, PR 1932)

Aprovado. Os comandos que o texto novo manda rodar são aceitos pela ferramenta, e nenhuma obrigação sai do texto.

- ci: 979d14a1812d7a4d58d8682c40136e21bcf962a5 verde

CI lido por `gh pr checks 1932`: concluídos, com sucesso ou pulados; `bateria (espera parecer)` estava pendente, à espera do parecer.

afrouxamento real: não. O diff muda só texto (dois agentes, uma skill e um fragmento). Ferramentas, hooks, catraca, `tests/config.json` e testes ficam iguais. O limite de 16 para abrir a segunda spec é o que a ferramenta já aplica; continua um mutante por guarda, e o texto passa a pedir um por operando.

## Critério → teste → resultado
| Critério (E900.626) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A ferramenta aceita o que o texto novo manda | autor simulado em repositório temporário | condição nova com `or` | passou, com a ressalva da spec inteira abaixo |
| O texto antigo levava à recusa descrita | mesma simulação, forma antiga | um mutante por linha, combinação com spec, log de rodada dirigida | confirmado em três dos quatro pontos |
| Nenhuma regra some | leitura do diff e classes de `tests/test_forge.py` que leem agentes, skills e invariantes | trechos de `invariantes` | 110 testes, OK |

## Cenários e resultado real

Repositório temporário com um arquivo em `bin/`, uma condição nova `a or b`, a spec e três testes. Ferramenta do head revisado.

| Cenário | Saída |
|---|---|
| Um mutante para a linha inteira, `--cobertura --base` | rc=1, `sem mutante` para cada operando |
| `--cobertura --base` junto com a spec | rc=2, `--cobertura e --base vêm juntos e sem SPEC` |
| Um mutante por operando, `--cobertura --base` sem spec | rc=0, condição coberta pelos dois |
| Volta, spec com `--base <head anterior>` e `--log` | rc=0, todos morreram |
| Esse log na conferência da entrega (`motivo_da_prova`) | recusado: `rodada dirigida (--base): a prova é a spec inteira` |
| Spec inteira, sem `--base` | não executada aqui: a ferramenta recusou com CPU estrangulada no cgroup |
| O mesmo log sem a linha `base=` | aceito por `motivo_da_prova` |
| Spec com 9, 16 e 17 mutantes (`validar_spec`) | 9 e 16 aceitas, 17 recusada |

- A linha "sem a linha `base=`" é um log editado à mão: mostra só que a recusa vem da rodada dirigida. A rodada inteira não foi observada nesta máquina.
- O limite antigo de 8 não levava a recusa: a ferramenta aceita a lista dividida ou não. O texto só deixou de pedir divisão antes da hora.
- A combinação recusada vinha de uma leitura possível do texto antigo do `tech-lead`; lidos como dois comandos, ele funcionava.

## Testes e mutação
- `tests/test_forge.py`, 27 classes que leem agentes, skills, invariantes, referências e neutralidade: `Ran 110 tests`, `OK`. A suíte inteira é a do CI.
- Sem teste novo e sem código de controle no diff: não há vermelho antes do verde nem mutantes declarados a rodar.
- `forge-check docs --base develop`: `docs: ok`.

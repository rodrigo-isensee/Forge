---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-protegidos
commit: a2e9c293fc38ea07cb93b4463e71c15ee113bb1d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, catraca com mais arquivos protegidos, depois da volta 2 (E900.681, PR 1935)

Aprovado. O bloqueante da volta anterior fechou e a política de conformidade responde como antes.

afrouxamento real: não. A lista só ganha cobertura em relação à base e ao head da volta anterior: nenhum item saiu e nenhum arquivo rastreado deixa de pedir o rótulo. Nenhum controle fica mais fraco.

- ci: a2e9c293fc38ea07cb93b4463e71c15ee113bb1d verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nos módulos de `hooks/` nomeados no changelog, arquivo, pasta e link pedem o rótulo | simulação em repositório temporário; `ModulosQueDecidemVeredito` | arquivo novo, mudado, apagado, pasta, link | passou |
| O módulo `hooks/conformidade.py` e a pasta `hooks/conformidade/` pedem o rótulo | simulação em repositório temporário; `ModulosQueDecidemVeredito` | arquivo, pasta | passou |
| Nos módulos de `bin/`, o que já valia continua | `ModulosQueDecidemVeredito` | arquivo, pasta, link | passou |
| Vizinho comum não pede | simulação com 22 vizinhos; `test_modulo_que_so_mede_e_comentario_seguem_sem_rotulo` | nome parecido, mesmo nome fora da pasta | passou |
| Nada saiu da lista | comparação com a base e com o head anterior | n/a | passou |
| A política segue como era | `PoliticaDeConformidade`; simulação | entrada nova, entrada removida, sem mudança | passou |
| O caso novo cai com a lista de antes da volta | classe do item com o `tests/catraca.py` de `7e8f2f21cc6223c8babd0f743916d14554b46354` | n/a | passou |

## Cenários e resultado real

### O que mudou na volta
Um commit sobre `7e8f2f21cc6223c8babd0f743916d14554b46354`: a lista de `tests/catraca.py`, o fragmento do changelog, o teste do item e duas specs de mutantes.

### Simulação
Script próprio sobre `violacoes_das_regras`, em repositórios temporários.
- Lista: contra a base `bc746deae3672610ad14162dc59d2f5a49da5f57` e contra o head anterior, nenhum item fora e nenhum arquivo rastreado perdido.
- Vizinhos: 22, nenhum pede o rótulo.
- Política: entrada nova válida passa sem violação; entrada removida acusa `R-CONFORMIDADE`; sem mudança, nada.

### Testes no head
Em cópia temporária do head (`git archive`):

```
python3 -B -m unittest tests.test_catraca.ModulosQueDecidemVeredito tests.test_catraca.PoliticaDeConformidade
Ran 32 tests in 78.771s
OK
```

### Vermelho antes do verde
Mesma cópia, com o `tests/catraca.py` de `7e8f2f21cc6223c8babd0f743916d14554b46354`:

```
python3 -B -m unittest tests.test_catraca.ModulosQueDecidemVeredito
Ran 5 tests in 13.386s
FAILED (failures=11)
```

O `forge-testes --vermelho` não foi usado: o pedido limita a rodada às classes do item. O resto do módulo e a suíte ficam com o CI do head.

### Mutação
As quatro specs `tests/mutantes/v052-catraca-protegidos*.json` passaram no CI do head (`mutação (specs do diff)`). Cada nome acrescentado tem mutante declarado. `bin/forge-mutante --cobertura --base 7e8f2f21cc6223c8babd0f743916d14554b46354` não lista condição sem mutante:

```
base=7e8f2f21cc6223c8babd0f743916d14554b46354 mb=7e8f2f21cc6223c8babd0f743916d14554b46354 rev=a2e9c293fc38ea07cb93b4463e71c15ee113bb1d
spec editada · tests/mutantes/v052-catraca-protegidos-3.json
```

A spec editada acompanha a linha nova da lista: o mutante passa a remover os dois nomes do mesmo módulo.

### CI
`gh pr checks 1935` no head: concluídos e verdes, fora o que espera os pareceres.

Acessibilidade: não se aplica (sem tela).

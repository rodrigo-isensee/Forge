---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-espera-inteira
commit: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 semáforo, espera inteira (PR 1270, E1.747)

- ci: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d verde

Escopo: o diff da entrega (`.githooks/pre-push`: validação de `FORGE_SEMAFORO_ESPERA_S` antes do semáforo; `tests/test_pre_push_semaforo.py`; spec de mutantes). Plano nascido da obrigação SEMAFORO-ESPERA-NAO-INTEIRA-ORFAO (sem `CA-n`: pedido de correção sem especificação nova).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| valor não inteiro (1.5) cai em 300 com aviso, sem órfão | test_espera_nao_inteira_cai_em_300_sem_orfao | decimal | passou |
| substituição de comando e crase no valor não executam | test_espera_com_substituicao_de_comando_nao_executa, test_espera_com_crase_nao_executa | injeção | passou |
| 20 dígitos não estouram a conta | test_espera_enorme_nao_estoura_a_conta | máximo (7 ou mais dígitos) | passou |
| espaço no valor | test_espera_com_espaco_cai_em_300 | espaço | passou |
| negativo, 0 e 08 (octal) | test_espera_negativa_zero_ou_com_zero_a_esquerda_cai_em_300 | mínimo, zero à esquerda | passou |
| vazio usa o padrão sem aviso | test_espera_vazia_cai_em_300_sem_aviso | vazio | passou |
| inteiro válido segue sem aviso | test_espera_inteira_valida_vale_sem_aviso | válido | passou |

Conferido à mão: 999999 casa e 5 seguido de quebra de linha é recusado. Nenhum teste removido ou enfraquecido (o diff dos testes só acrescenta).

## Vermelho antes do verde
`bin/forge-testes --vermelho d7841adc --modulos tests.test_pre_push_semaforo`:
```
vermelho: base=d7841adcf39c head=320bf7caf89b módulos=test_pre_push_semaforo (restrito por --modulos)
revertidos à base: .githooks/pre-push, changelog.d/v049-semaforo-espera-inteira.md
... (6 testes novos: H=ok · B=falha · prova (asserção))
contagem: não prova (passa na base)=11; prova (asserção)=6
```
Os 11 que passam na base são os 9 antigos mais vazio e válido (controles, não regra nova).

## Mutantes
`bin/forge-mutante --cobertura --base d7841adc`: `não coberto: .githooks/pre-push` (shell, fora do alcance da ferramenta por desenho). Conferência à mão: uma única linha de guarda mudada (o `if` da validação do teto), com 3 mutantes (some, 30 dígitos, zero à esquerda).
`bin/forge-mutante tests/mutantes/v049-semaforo-espera-inteira.json`:
```
M1 · morreu · .githooks/pre-push:655 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M2 · morreu · .githooks/pre-push:655
M3 · morreu · .githooks/pre-push:655
```

## Cenários e resultado real
Suíte inteira: só o CI (check-run `bateria` e partes da suíte do sha 320bf7ca, todos pass; `catraca` pass). Acessibilidade e E2E: não se aplicam (hook de shell).

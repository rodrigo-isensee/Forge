---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-cobertura-preparo
commit: 3039340bf5d9d83e96468014edc387264b895610
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 cobertura, preparação sem crédito (PR 1385, E1.1393)

- ci: 3039340bf5d9d83e96468014edc387264b895610 verde

O run `CI` 48572409361 do head 3039340b terminou `success` (todas as partes da suíte, `bateria`, `teto de pulados`, `instalação`). O `bb5b1760` acima dele só acrescenta `docs/reviews/v049-cobertura-preparo.md`; o run dele estava em andamento na leitura e não entra no parecer.

## Escopo
Diff da base 261ce0da a 3039340b: `bin/forge-mutante` (teto de condições soma os operandos de and/or; análise em peças: `inicios_das_linhas`, `intervalo`, `nos_de_condicao`, `folhas`; `descontar_editadas` devolve os pares), `bin/forge-testes` (mapa), os mutantes e dois testes. Sem especificação de UX nem contrato de API; sem gatilho de segurança neste item (os ataques T6 e S-A3a vêm do pedido).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teto soma os operandos de and/or (T6, S-A3a) | `test_cobertura_por_operando.CondicaoNova.test_soma_de_operandos_acima_do_teto_sai_2` | 5001 operandos sai 2; 5000 é guarda (sai 1) | passou |
| `condicoes` usa a árvore recebida e analisa o texto só uma vez | `test_cobertura_por_operando.Preparo.test_condicoes_usa_a_arvore_recebida` | árvore dada vs. texto sem árvore (vazio) | passou |
| Mapa do `forge-testes` inclui o módulo novo | `test_testes_tocados` (222 testes, 1 pulado herdado, sem skip novo no diff) | n/a | passou |
| Refatoração sem mudar o veredito do `--cobertura` | mutantes M1 a M4 e guarda-sem-mutante-9 (M57 a M61, M63) | linhas 661, 668, 670, 804 | passou |

## Vermelho antes do verde
```
vermelho: base=261ce0da1f64 head=bb5b1760f286 módulos=test_cobertura_por_operando (restrito por --modulos)
revertidos à base: bin/forge-mutante, bin/forge-testes, changelog.d/v049-cobertura-preparo.md, docs/reviews/v049-cobertura-preparo.md
tests.test_cobertura_por_operando.CondicaoNova.test_soma_de_operandos_acima_do_teto_sai_2 · H=ok · B=falha · prova (asserção)
tests.test_cobertura_por_operando.Preparo.test_condicoes_usa_a_arvore_recebida · H=ok · B=erro · prova (exceção)
contagem: prova (asserção)=1; prova (exceção)=1
```

## Mutação (oficial, rodada pelo Controlador fora do sandbox)
- `/root/.forge-contrib/mutante-1385-a.log` (pedido v049-cobertura-preparo, rev=3039340bf5d9): M1 morreu (661), M2 morreu (668), M3 morreu (670), M4 morreu (804).
- `/root/.forge-contrib/mutante-1385-b.log` (guarda-sem-mutante-9, rev=3039340bf5d9): M57, M58, M59 (756), M60 (747), M61 (804), M63 (783) morreram; 6 de 6; nenhum sobrevivente, nenhum erro.
- Lista contra o diff (`forge-mutante --cobertura --base 261ce0da1f64`, rev=bb5b1760, delta só de docs): toda condição mudada tem mutante: 661 (M1), 668 (M2), 670 (M3), 804 (M61 e M4); nenhuma sem mutante.

## Observações
Os demais testes do cartão entram com o P1b (docstring do módulo); a ausência deles aqui é escopo declarado, não lacuna.

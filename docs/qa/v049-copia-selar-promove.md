---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: c3f9efd5c755c8e43cd2f05d3f15ecbd594483db
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-22
---
# QA: v049, `deps --selar` promove a espera conferida a modelo (PR 1658, E1.3368, volta 2)

- ci: c3f9efd5c755c8e43cd2f05d3f15ecbd594483db verde
<!-- check-runs do commit: suíte 10/10, mutação (specs do diff), catraca, instalação e verificações longas passaram; só `bateria` e `bateria (pareceres)`, que esperam o parecer, falharam. -->

Aprovado: o bloqueante A1 e o A2 do parecer do `f3c25206f` estão corrigidos. Só o delta `f3c25206f..c3f9efd5c` fora dos pareceres foi revisto; o resto segue valendo. Não afrouxa. O head do PR (`93084f914`) só soma pareceres ao commit revisado.

## Achados
- A3 (recomendado) bin/forge-copia:905 · Segue aberto, cortado para o segundo PR (está no corpo do PR): `--selar --seco` diz `promoveria` quando o destino ou a âncora já existe, e a promoção real recusa.

## Reteste com instalação real
Fluxo completo, com o gerenciador e a configuração da stack do projeto: `--instalar`, `deps --selar` sem `--seco` e, na completa, uma segunda cópia nova. O caso 1 é o par de pacotes do A1, ambos com dependências opcionais por plataforma; o caso 2 soma a ele outras ferramentas de build e de verificação. Linux x64.

| Critério | Fronteira protegida | Caso 1 | Caso 2 |
|---|---|---|---|
| instalação completa é promovida (A1) | dependência aninhada e sobra no topo | 15 de 49 presentes, `promovida`; a cópia nova usou o modelo | 132 de 252, `promovida`; a cópia nova usou o modelo |
| sem as de dev, por variável de ambiente de produção | dependência de dev ausente | recusada (falta 1) | recusada (falta 114) |
| sem as de dev, por opção de omitir | idem | recusada (falta 1) | recusada (falta 114) |
| sem as opcionais | binário desta plataforma | recusada (falta 4) | recusada (falta 8) |

## Outros critérios do delta
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| conferência que não é arquivo é recusada (A2) | `test_conferencia_link_trocado_por_arquivo_na_releitura_recusa` | link na lista, arquivo na releitura | passou |
| a cópia aninhada que falta recusa | `test_t12_a_copia_aninhada_que_falta_recusa` | a do topo não a substitui | passou |
| sem aninhada vale a da pasta de cima | `test_t13_sem_copia_aninhada_vale_a_da_pasta_de_cima` | citação de pacote interno e local | passou |

## Testes e vermelho antes do verde
`python3 -m unittest tests.test_forge_copia_deps`: 93 testes, OK.

`bin/forge-testes --vermelho f3c25206fd846186317c4f7dbef2d4c3d1bb7433 --modulos test_forge_copia_deps`, rc=0:

```
contagem: não prova (passa na base)=90; prova (asserção)=3
```

Os três, rodados à parte numa cópia com o `bin/forge-copia` do `f3c25206f`, falham: o do link (a base diz `promovida`), o `t11` e o `t12`. O commit `db9a5f395` (testes) vem antes do código.

## Mutantes
Sem rodada local, por causa da carga da máquina: valem os check-runs `mutação (specs do diff)` do `c3f9efd5c`, todos com sucesso, inclusive as specs `-5`, `-7` e `-9`, que mudaram nesta volta.

`bin/forge-mutante --cobertura --base f3c25206fd846186317c4f7dbef2d4c3d1bb7433`, rc=0: as linhas de guarda mudadas em `bin/forge-copia` (755, 762 e 796) saíram `coberta`.

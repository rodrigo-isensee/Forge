---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teto-do-registro-unico
commit: 5069d3c287d30dc2611613650fc8aff8bbfd5072
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, teto de leitura do pedido nos leitores do forge-check (E1.3650, parecer E1.3756, PR 1710)

- ci: 5069d3c287d30dc2611613650fc8aff8bbfd5072 verde

Check-runs do sha lidos pela API: 10 partes da suíte, mutação das duas specs do diff, instalação, catraca e teto de pulados em success. As falhas restantes no sha são a `catraca` (espera o rótulo do dono) e uma `catraca (conferência)` de um run anterior, refeita em success. A suíte não foi rerrodada aqui.

## Veredito
Aprovado. O código faz o que o pedido diz, nas fronteiras de tamanho e de data.

**Afrouxamento real: sim.** O PR continua em rascunho e sem o rótulo, que é do dono.

O que muda para quem usa, até 10/01/2027 23:59:59 UTC (20:59:59 em Brasília):
- Um pedido (`docs/pedidos/<x>.md`) ou um arquivado (`docs/pedidos/arquivo/<x>.md`), com nome que não começa por `_`, entre 1.048.577 e 2.000.000 bytes, passa a ser lido. Antes, a leitura saía `grande`.
- Isso vale para o registro citado, o `Depende de:`, as decisões cobradas, o autorrelato e a citação de linha: onde havia a recusa por tamanho, o conteúdo agora é julgado.
- Em 11/01 00:00 UTC (21:00 de 10/01 em Brasília) o limite volta sozinho a 1.048.576 bytes.
- Desenho, fala, modelo e retomada seguem em 1.048.576 bytes em qualquer data.
- As duas mensagens `registro grande demais` passam a dizer o teto do dia.

## Critério → teste → resultado
| Critério (E1.3650 e brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pedido de até 2 MB é lido no prazo | `test_pedido_de_2_mb_e_lido_ate_o_ultimo_dia_e_mais_1_byte_nao` e sonda | 2.000.000 e 2.000.001 | passou |
| Arquivado segue o teto do pedido | `test_historico_arquivado_e_citado_com_o_teto_do_pedido` e sonda | pasta `arquivo/` | passou |
| Vencido o prazo, volta ao teto do leitor | `test_vencido_o_prazo_volta_sozinho_ao_teto_de_hoje` e sonda | 1.048.576 e 1.048.577 | passou |
| Último dia e o seguinte, em UTC | sonda com o relógio fixado | 10/01 23:59:59Z e 11/01 00:00:00Z | passou |
| Fuso e variável de ambiente não adiam | `test_fuso_e_variavel_de_ambiente_nao_adiam_o_prazo` e sonda | 20:59:59 e 21:00:00 em -03 | passou |
| O que não é pedido não amplia | `test_o_que_nao_e_pedido_fica_no_teto_de_hoje`, `test_retomada_nao_e_pedido` | modelo, fala, desenho | passou |
| Nome de pedido que resolve fora dele não amplia | `test_link_com_nome_de_pedido_para_outra_pasta_nao_amplia` | caminho resolvido | passou |
| A recusa diz o teto do dia | `test_a_recusa_diz_o_teto_do_dia` | antes e depois do prazo | passou |
| Cópias parciais do plugin sem mudar asserção | comparação por AST e rodada sem o conserto | n/a | passou |

## Sonda de fronteiras (base 01d6f5b9 contra 5069d3c2)
Script próprio, fora do repositório: chama `ler_registro` e `linhas_da_fonte` com o relógio do `forge_erros` fixado, nos tamanhos 1.000.000, 1.048.576, 1.048.577, 2.000.000 e 2.000.001, em pedido, arquivado, `_modelo.md` e fala. Os dois leitores concordaram em todos os casos.

| Instante | Base: pedido e arquivado leem até | Head: pedido e arquivado leem até | Head: modelo e fala |
|---|---|---|---|
| 09/01 12:00Z | 1.048.576 | 2.000.000 | 1.048.576 |
| 10/01 00:00Z | 1.048.576 | 2.000.000 | 1.048.576 |
| 10/01 20:59:59 -03 | 1.048.576 | 2.000.000 | 1.048.576 |
| 10/01 23:59:59Z | 1.048.576 | 2.000.000 | 1.048.576 |
| 10/01 21:00:00 -03 | 1.048.576 | 1.048.576 | 1.048.576 |
| 11/01 00:00:00Z | 1.048.576 | 1.048.576 | 1.048.576 |

Nos tamanhos testados, o byte seguinte a cada limite da tabela saiu `grande`.

## Cópias parciais do plugin
- AST das chamadas de asserção, base contra 5069d3c2: `test_brief_forma_aceita.py` 57 antes e 57 depois, `test_conferente_estavel.py` 12 e 12, `test_forge.py` 2031 e 2031; nenhum teste com asserção diferente.
- Em `test_forge.py` mudou só o dado de entrada de dois casos (de 1 MiB mais 1 para 2.000.001 bytes), para seguirem acima do teto em qualquer data.
- Com os dois arquivos de teste da base sobre o código do head, `EscritaDoDestino` e `AgenteNoPlugin` falham (`bin/forge_erros.py ausente ao lado do forge-check`): 12 testes, 9 falhas contando os subtestes. O conserto é necessário e só acrescenta o módulo à cópia.

## Vermelho antes do verde
`bin/forge-testes --vermelho 01d6f5b9 --modulos test_teto_do_registro`
```
vermelho: base=01d6f5b935f3 head=9c392715fa25 módulos=test_teto_do_registro (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, bin/forge_erros.py, changelog.d/v049-teto-do-registro-unico.md, docs/reviews/v049-teto-do-registro-unico.md, docs/security/v049-teto-do-registro-unico.md
contagem: não prova (passa na base)=4; prova (asserção)=4
```
O head da rodada é o 5069d3c2 mais os dois commits de parecer. Os 4 que passam na base guardam o que não pode ampliar (vencido, não pedido, nome que resolve fora, retomada).

## Mutantes
- Lista contra o diff: cada linha de guarda mudada em `bin/` tem mutante. `bin/forge-mutante --cobertura --base 01d6f5b9` não apontou condição sem mutante.
- Local: 3 tentativas de `tests/mutantes/v049-teto-do-registro-unico.json`, todas sem execução (semáforo saiu 3, CPU estrangulada no cgroup). Vale a rodada do CI no sha, jobs 159289543302 e 159289543000, sem os ids:
```
morreu · bin/forge_erros.py:75
morreu · bin/forge-check:9755
morreu · bin/forge-check:9709 (nome que abre com `_`)
morreu · bin/forge-check:9709 (pasta `arquivo/`)
morreu · bin/forge-check:9767
morreu · bin/forge-check:10918
morreu · bin/forge-check:10533
morreu · bin/forge-check:10554
morreu · bin/forge-check:9771 (spec par-p2-criterio-forma-4)
```

## Testes afetados e merge
- `test_teto_do_registro`, `DecisoesCobradas`, `CriterioDeParada`, `test_forge_erros`, `test_brief_forma_aceita` e `test_conferente_estavel`: 153 testes, OK.
- `git merge-tree` com a `develop` em 9ed04c85: sem conflito.
- Acessibilidade e E2E: n/a (sem tela).

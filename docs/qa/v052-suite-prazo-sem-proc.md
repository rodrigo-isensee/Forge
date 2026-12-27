---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-sem-proc
commit: 868c024ebd29d851998c51ccc91785776687222f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v052 E900.416 (PR 1804)

Aprovado. Com a leitura dos descendentes falhando, na execução e na descoberta, a parte avisa o que não leu, publica a anotação e sai vermelha; na execução, os grupos dos filhos morrem. Com a leitura sã, nada muda.

- ci: 868c024ebd29d851998c51ccc91785776687222f verde

Check-runs do commit (rodada 51883754815): 10 partes da suíte, `mutação (specs do diff)`, `bateria (python 3.14)`, instalação, teto de pulados e catraca com sucesso; os pulados são os do push na develop e a cobertura informativa.

Afrouxamento real: não. Na comparação com a develop, o encerramento passa a cobrir um caso a mais; prazo, guarda de completude e código de saída não mudaram, e nenhuma asserção saiu dos testes.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Na execução, o grupo do filho morre, a anotação sai e o código é vermelho | `PrazoDaParte.test_sem_proc_no_estouro_os_grupos_sao_mortos_e_a_anotacao_sai` e sonda | leitura de `/proc` falhando | passou |
| Na descoberta, a anotação sai com o arquivo e o código é vermelho | `PrazoDaParte.test_sem_proc_no_estouro_da_descoberta_a_anotacao_sai` e sonda | estouro sem filho lançado | passou |
| O caminho são segue igual, sem aviso | `PrazoDaParte.test_filho_preso_sai_vermelho_com_a_unidade_e_sem_netos_vivos` (no CI) | leitura sã no estouro | passou |

Na descoberta ainda não há filho lançado: o que o teste cobre ali é o aviso, a anotação e o código. O processo solto por um import segue vivo quando a leitura falha, como o corpo do PR declara.

## Cenários e resultado real

Sonda própria, sobre um repositório de brinquedo, falhando a leitura em pontos que os testes entregues não usam (eles trocam só a função que lê o identificador do processo). 4 testes, `OK`, 37,9 s:

| Falha injetada | Momento | Código | Anotações | Linha de aviso | Grupo do filho | Traceback |
|---|---|---|---|---|---|---|
| ligação do próprio processo | execução | 1 | 1 | sim (`OSError`) | encerrado | não |
| leitura de arquivo | execução | 1 | 1 | sim (`PermissionError`) | encerrado | não |
| ligação do próprio processo | descoberta | 1 | 1 | sim (`OSError`) | sem filho | não |
| leitura de arquivo | descoberta | 1 | 1 | sim (`PermissionError`) | sem filho | não |

As falhas foram injetadas; não houve teste com um `/proc` de fato ilegível.

`forge-testes --vermelho 1421b8e644c169aa66a55d7a5eac2415d2869698 --modulos test_suite_partes` (saída 0; as linhas `não prova (passa na base)` ficaram de fora):

```
vermelho: base=1421b8e644c1 head=a37235b6bbac módulos=test_suite_partes (restrito por --modulos)
revertidos à base: changelog.d/v052-suite-prazo-sem-proc.md, docs/security/v052-suite-prazo-sem-proc.md, scripts/suite-partes.py
mantidos no HEAD: tests/mutantes/v052-suite-prazo-sem-proc.json, tests/test_suite_partes.py
tests.test_suite_partes.PrazoDaParte.test_sem_proc_no_estouro_da_descoberta_a_anotacao_sai · H=ok · B=erro · prova (exceção)
tests.test_suite_partes.PrazoDaParte.test_sem_proc_no_estouro_os_grupos_sao_mortos_e_a_anotacao_sai · H=ok · B=erro · prova (exceção)
```

O head `a37235b6b` só soma o parecer de segurança ao código revisado.

Mutantes: `forge-mutante tests/mutantes/v052-suite-prazo-sem-proc.json` recusou duas vezes nesta máquina (saída 2, `CPU estrangulada no cgroup. Nada foi executado`). Não os rodei por outro meio; vale o check `mutação (specs do diff)` do commit revisado, verde. A lista confere com o diff: tratamento da falha, encerramento dos grupos sob falha e os dois sentidos da condição do aviso. `forge-mutante --cobertura --base 1421b8e644c169aa66a55d7a5eac2415d2869698` (saída 0) dá a condição do aviso, `scripts/suite-partes.py:143`, como coberta.

O teste da execução desliga, no filho de brinquedo, o vigia que encerraria o grupo por conta própria; assim só o encerramento do estouro solta a trava, e o mutante da guarda do grupo tem o que derrubar.

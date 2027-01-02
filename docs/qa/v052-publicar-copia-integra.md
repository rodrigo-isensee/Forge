---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-copia-integra
commit: 4611ef82cb61b0dc294c5403b89da7d05823f9db
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-02
---
# QA: v052 E900.1822, conferência da cópia antes de publicar aprovação (PR 2102)

Aprovado. A cópia íntegra publica, a cópia que não confere recusa sem gravar nada e o parecer que reprova não paga a conferência. Fica um recomendado sobre o texto da recusa.

afrouxamento real: não. A mudança só acrescenta uma recusa antes de publicar aprovação. O prazo padrão das outras leituras do git segue o mesmo, e o diff não remove teste, regra nem item protegido. A catraca pede o rótulo porque o arquivo alterado é protegido.

- ci: 4611ef82cb61b0dc294c5403b89da7d05823f9db verde

## Achados

- A1 (recomendado) bin/forge_pareceres.py:749 · Com dano na base de objetos compartilhada, a cópia nova do forge-copia usa a mesma base e também é recusada (reproduzido em casa temporária, 2 cópias). A mensagem só manda criar outra cópia; falta apontar o conserto da base (forge-copia base).

## Critério → teste → resultado
Não há especificação com `CA-n`: os critérios vêm do item do pedido. Os testes são de `tests/test_publicar_copia_integra.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia íntegra publica | `test_copia_integra_publica`, os dois de `CopiaDoForgeCopia`, S1, S2, S9, S11 | solta, em pacote, worktree, com base de objetos | passou |
| Cópia alterada recusa sem gravar | os três `test_copia_que_nao_confere_*`, S3 a S7, S10, S12 | aprovado e riscos-aceitos; nenhum POST | passou |
| Reprovado não paga a conferência | `test_reprovado_nao_paga_a_conferencia`, S8 | zero chamadas do `git fsck` | passou |
| Conferência que não termina recusa | `test_prazo_vencido_recusa`, `test_o_prazo_e_proprio_e_so_da_conferencia` | prazo de 120 s só nela | passou |
| Custo cabe no prazo | medição abaixo | máquina carregada | passou |

## Como foi sondado
À mão, com GitHub de mentira, em repositórios e pastas temporários criados por este QA. As entradas estão no bloco de sondas.

## Sondas
- S1 · cópia sã, objetos soltos, aprovado · espera: publica · obtido: publica, agregado success
- S2 · cópia sã, objetos em pacote · espera: publica · obtido: publica, agregado success
- S3 · conteúdo trocado em objeto do commit, aprovado e riscos-aceitos · espera: recusa sem gravar · obtido: recusa (fsck 3), nenhum POST
- S4 · conteúdo trocado em objeto só do histórico · espera: recusa sem gravar · obtido: recusa (fsck 3), nenhum POST
- S5 · um byte virado no pacote · espera: recusa sem gravar · obtido: recusa (fsck 6), nenhum POST
- S6 · objeto do histórico apagado · espera: recusa sem gravar · obtido: recusa (fsck 2), nenhum POST
- S7 · índice estragado, e à parte reflog apontando objeto ausente · espera: recusa sem gravar · obtido: recusa (fsck 128 e 2), nenhum POST
- S8 · objeto trocado, veredito reprovado · espera: publica sem conferir · obtido: publica, zero chamadas do fsck
- S9 · worktree sã · espera: publica · obtido: publica
- S10 · objeto trocado no repositório principal, publicando da worktree · espera: recusa · obtido: recusa (fsck 3), nenhum POST
- S11 · base de objetos sã · espera: publica · obtido: publica
- S12 · objeto trocado na base de objetos · espera: recusa · obtido: recusa (fsck 3), nenhum POST
- S13 · arquivo de trabalho editado sem commit · espera: publica, o item confere os objetos do git · obtido: publica

## Tempo a mais
Medido com a função do PR, só leitura, em cota de 4 CPUs. O `cpu.pressure` não existe nesta máquina; a janela é a do `cpu.stat`.

| Condição | Cópia de revisão (forge-copia) | Cópia principal do repositório | Folga até 120 s (pior caso) |
|---|---|---|---|
| carga natural (loadavg 3,9 a 5,8) | 8,6 s e 9,1 s | 14,6 s | 105 s |
| presa a 1 CPU com 3 laços concorrentes (loadavg 5,8 a 7,3) | 36,3 s | 53,4 s | 66 s |

- carga natural: `usage_usec` 84861704207 a 84968739824; `throttled_usec` 65786861262 a 65791692514
- presa: `usage_usec` 84976237774 a 85254529610; `throttled_usec` 65791968468 a 65802154317

O `--full` confere também a base de objetos compartilhada (91 mil objetos em pacote hoje), então o tempo cresce com ela, não só com a cópia.

## Teste do item, vermelho antes do verde e mutação
`python3 -m unittest -v tests.test_publicar_copia_integra` no head: `Ran 9 tests`, `OK`.

`bin/forge-testes --vermelho c354a155ea09ec18eeeac0bdd1fd8d2c50d20e7e --modulos test_publicar_copia_integra` (rodado como root, aviso da própria ferramenta):

```
vermelho: base=c354a155ea09 head=4611ef82cb61 módulos=test_publicar_copia_integra (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-publicar-copia-integra.md
mantidos no HEAD: tests/mutantes/v052-publicar-copia-integra.json, tests/test_publicar_copia_integra.py
contagem: não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=4
```

Os 4 que passam na base são os de cópia íntegra e o do reprovado, que guardam o comportamento que não pode mudar.

Mutação: não rodada nesta máquina. Registro do CI, job `mutação (specs do diff)` (164916954272), sobre a junção do head na develop `5b1c87f5708f`: os 4 mutantes de `tests/mutantes/v052-publicar-copia-integra.json` morreram, nas guardas `bin/forge_pareceres.py:748` (erro e prazo vencido), `:787` (reprovado) e `:495` (prazo próprio). A lista cobre as linhas de guarda do diff; `bin/forge-mutante --cobertura --base c354a155ea09` não apontou condição sem mutante.

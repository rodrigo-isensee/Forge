---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-sem-objeto-trocado
commit: 1f8d3d4aced987dc3edbad7dbff0ba4a785fb555
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052 E900.1951, a aprovação não sai de cópia com histórico trocado (PR 2120)

Aprovado. A cópia limpa publica a aprovação; com objeto substituto ou enxerto, a aprovação e o `riscos-aceitos` são recusados sem gravar nada, e a reprovação segue saindo. Sem achados.

afrouxamento real: não. O diff só acrescenta uma recusa antes de publicar aprovação; nenhuma recusa, regra ou teste sai. A mudança em `tests/test_publicar_copia_integra.py` move a preparação para uma classe comum e dá um parâmetro ao ajudante `recusa`, com o mesmo padrão de antes nos testes antigos. A catraca pede o rótulo porque o arquivo alterado é protegido.

- ci: 1f8d3d4aced987dc3edbad7dbff0ba4a785fb555 verde

## Critério → teste → resultado
Não há especificação com `CA-n`: os critérios vêm do item do pedido. Os testes são de `tests/test_publicar_copia_integra.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia limpa publica | `test_copia_integra_publica`, os dois de `CopiaDoForgeCopia`, S1, S9, S10, S13 | worktree, base de objetos, troca já apagada | passou |
| Substituto solto recusa | `test_objeto_substituto_solto_recusa_e_diz_o_que_fazer`, S2 | blob, commit e árvore; aprovado e riscos-aceitos | passou |
| Substituto empacotado recusa | `test_objeto_substituto_empacotado_recusa`, S3 | ref só em packed-refs | passou |
| Enxerto recusa | `test_enxerto_recusa`, `test_variavel_do_ambiente_recusa`, S4, S8 | arquivo vazio, link sem alvo, variável presente | passou |
| Leitura que não se faz recusa | `test_leitura_que_falha_recusa`, `test_sem_proc_recusa_e_a_mensagem_diz`, `test_sem_o_forge_copia_ao_lado_recusa`, S5 | falha fechada | passou |
| A leitura é da própria cópia | `test_a_leitura_e_da_propria_copia_com_outra_no_ambiente`, S6 | `GIT_*` herdada | passou |
| Reprovado passa em todos os estados | `test_reprovado_nao_paga_a_conferencia_do_historico`, S12 | 18 estados | passou |

## Como foi sondado
Com o `gh` falso de `tests/test_forge_pareceres.py`, cada caso num repositório descartável em pasta temporária deste QA. Nada foi publicado pelas sondas nem pelos testes. A tabela cruzou 18 estados da cópia com os três vereditos; em toda recusa não houve nenhum POST.

## Sondas
- S1 · cópia limpa e worktree limpa · espera: publica os três vereditos · obtido: publica
- S2 · substituto solto de blob, de commit e de árvore · espera: recusa a aprovação · obtido: recusa pelo histórico, nenhum POST
- S3 · substituto com ref empacotada e objetos em pacote · espera: recusa · obtido: recusa pelo histórico
- S4 · enxerto com conteúdo, vazio e link sem alvo · espera: recusa · obtido: recusa pelo histórico
- S5 · ref quebrada em refs/replace · espera: recusa · obtido: recusa pelo histórico
- S6 · substituto numa cópia com core.useReplaceRefs=false e com GIT_NO_REPLACE_OBJECTS=1 · espera: recusa · obtido: recusa
- S7 · worktree com a troca no repositório principal · espera: recusa · obtido: recusa
- S8 · cópia limpa com GIT_REPLACE_REF_BASE ou GIT_GRAFT_FILE · espera: recusa · obtido: recusa
- S9 · substituto criado e apagado com git replace -d · espera: publica · obtido: publica
- S10 · cópia limpa com GIT_NO_REPLACE_OBJECTS=1 · espera: publica · obtido: publica
- S11 · repositório reftable, limpo e com substituto · espera: passa e recusa · obtido: passa e recusa
- S12 · reprovado em cada um dos 18 estados · espera: publica · obtido: publica, agregado pending
- S13 · a conferência, só leitura, na cópia de revisão do forge-copia e no repositório principal · espera: passa · obtido: passa, cerca de 0,06 s

## Quebras de propósito
Em duas extrações descartáveis do head, rodando só a classe `HistoricoOriginal` (9 testes).

| Quebra | Resultado |
|---|---|
| `conferir_copia` só com o veredito `aprovado` | caiu: `test_objeto_substituto_solto_recusa_e_diz_o_que_fazer` no caso `riscos-aceitos` (1 falha) |
| `or` vira `and` na condição da recusa | caiu: 11 falhas, entre elas enxerto, substituto solto e empacotado e variável do ambiente |

## Vermelho antes do verde
`bin/forge-testes --vermelho bc1dc22b04b20ece3b6363209b10e99805f423ad --modulos test_publicar_copia_integra`, saída 0. Rodada como root.

```
vermelho: base=bc1dc22b04b2 head=1f8d3d4aced9 módulos=test_publicar_copia_integra (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-publicar-sem-objeto-trocado.md
mantidos no HEAD: tests/mutantes/v052-publicar-sem-objeto-trocado.json, tests/test_publicar_copia_integra.py
contagem: não prova (passa na base)=10; prova (asserção)=8
```

Dos 9 testes novos, 8 caem na base. O nono, o do reprovado, guarda o que não pode mudar e passa nas duas.

## Mutantes
Do registro do CI do PR (job 165013786208); nenhuma mutação rodou nesta máquina.

```
base=bc1dc22b04b20ece3b6363209b10e99805f423ad mb=bc1dc22b04b20ece3b6363209b10e99805f423ad rev=edbdb9ecf2b38acdfa75d1008a1bb604c9b2c528
forge-mutante: pedido=v052-publicar-sem-objeto-trocado rev=edbdb9ecf2b3 spec=9c61389be993db8a23087d98b13bc6a71a24225e5667fe21df2f92ffde7f2db4
M1 · morreu · bin/forge_pareceres.py:759
M2 · morreu · bin/forge_pareceres.py:759
M3 · morreu · bin/forge_pareceres.py:758
M4 · morreu · bin/forge_pareceres.py:755 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M5 · morreu · bin/forge_pareceres.py:768
M6 · morreu · bin/forge_pareceres.py:757
```

`bin/forge-mutante --cobertura --base bc1dc22b04b20ece3b6363209b10e99805f423ad` lista as linhas 757 e 759 como cobertas (M6; M1 e M2).

## Limites
- A suíte inteira e a instalação são as do CI do head; aqui rodaram só o módulo do item, a classe nova nas quebras e as sondas.
- Máquina sem `/proc` não foi usada: o teste simula a falta. Ali toda aprovação é recusada, como o PR e a mensagem dizem.

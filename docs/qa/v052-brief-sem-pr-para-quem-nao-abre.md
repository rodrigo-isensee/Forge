---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-sem-pr-para-quem-nao-abre
commit: 0ffc960ef37b2b73047636bd8c5f5442593af14f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052 E900.1914 (PR 2114, entrega E900.1877)

- ci: 0ffc960ef37b2b73047636bd8c5f5442593af14f verde
<!-- gh pr checks 2114: concluídos e verdes, fora os status de espera de parecer e de rótulo -->

## Achados
- A1 (recomendado) bin/forge-check:12389 · sem PR, o brief de review e de QA ainda diz "peça ao autor o PR em rascunho", e o autor que não é tech-lead não o abre; texto anterior a este PR, mesma classe: dizer "peça ao tech-lead" (cartão)

## Sondas
- S1 · brief de codigo, base e head, 12 papéis, sem consulta ao PR, sem PR e com PR · espera: só as duas frases mudam, para quem não é tech-lead · obtido: 9 papéis com 2 linhas trocadas, tech-lead igual, 2 sem Bash iguais
- S2 · brief de review, qa e seguranca, base e head, com PR · espera: nenhuma mudança · obtido: saída igual nos papéis que recebem brief; os 2 sem Bash são recusados igual nos dois lados
- S3 · brief de review ao QA, sem PR, no head · espera: nenhuma ordem de PR a quem não abre · obtido: 1 linha "peça ao autor o PR em rascunho" (A1)

## Plano
Obrigações (pedido v052, E900.1877): O1, o brief só manda abrir o PR a quem a política do hook deixa; O2, os outros papéis leem que o envio da branch é deles e que o tech-lead abre o PR; O3, o brief ao tech-lead não muda; O4, as provas exigidas são as mesmas; O5, a lista vem da política do hook.

Bordas: com PR, sem PR e PR não consultável; sem branch (marcador); política ilegível; papel sem Bash; etapas de parecer; projeto fora do Forge. Permissões: todos os papéis de `agents/` e das stacks. Acessibilidade: não se aplica (sem tela).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1 | `test_papel_que_o_hook_nao_deixa_abrir_pr_nao_recebe_a_ordem`; S1 | papel fora de `pr_criar` | passou |
| O2 | o mesmo; `test_sem_branch_o_marcador_segue_a_mesma_regra`; S1 | sem branch | passou |
| O3 | `test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez`; S1 | com PR, sem PR, sem consulta | passou |
| O4 | `test_fora_as_duas_frases_as_provas_sao_as_do_tech_lead`; S1, S2 | n/a | passou |
| O5 | `test_quem_abre_vem_da_politica_do_hook` | política ilegível | passou |

## Cenários e resultado real

### Brief base x head
Pedido de mentira numa pasta vazia própria; `forge-check brief gerar` com o script da base `667c9605e` (`git archive`) e com o do head, sem gravar. Na etapa `codigo`, as duas diferenças por papel são a frase da prova do CI ("abra o PR em rascunho já no primeiro commit" vira "o envio da branch é seu e quem abre o PR é o tech-lead") e a nota da descrição ("o corpo do comando de criação" vira "o corpo do PR, que o tech-lead abre com o `--body-file`"). Software architect e UX designer, sem Bash, não recebem nenhuma das duas, na base e no head. A etapa `pr` não foi comparada pela linha de comando: o gerador a recusa no pedido de mentira, igual nos dois lados.

### Teste do item, com e sem o conserto
Com o conserto: `python3 -m unittest -v tests.test_brief_rascunho_primeiro_commit`, 8 testes, OK; `tests.test_forge_mutante.ConferirTodas`, 12 testes, OK.

Sem o conserto, em cópia temporária, sem commit (`bin/forge-testes --vermelho 667c9605e75cc226b213182509f6858be7d12703 --modulos test_brief_rascunho_primeiro_commit`):

```
vermelho: base=667c9605e75c head=0ffc960ef37b módulos=test_brief_rascunho_primeiro_commit (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-sem-pr-para-quem-nao-abre.md
...test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez · H=ok · B=ok · não prova (passa na base)
...test_fora_as_duas_frases_as_provas_sao_as_do_tech_lead · H=ok · B=falha · prova (asserção)
...test_guia_manda_o_mesmo_e_registra_a_troca_da_decisao · H=ok · B=ok · não prova (passa na base)
...test_papel_que_o_hook_nao_deixa_abrir_pr_nao_recebe_a_ordem · H=ok · B=falha · prova (asserção)
...test_parecer_e_projeto_fora_do_forge_ficam_sem_a_ordem · H=ok · B=ok · não prova (passa na base)
...test_quem_abre_vem_da_politica_do_hook · H=ok · B=erro · prova (API ausente)
...test_sem_branch_o_marcador_segue_a_mesma_regra · H=ok · B=erro · prova (API ausente)
...test_sem_pr_a_prova_segue_pendente_e_nao_descumprida · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=4; prova (API ausente)=2; prova (asserção)=2
```

Os 4 que passam na base guardam o que não devia mudar.

O valor esperado trocado em `test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez` aperta o teste: a ordem de abrir segue contada 1 vez, e as outras três frases passam a ser contadas. O destino padrão do arnês passou a ser o tech-lead porque só ele recebe a ordem; o caso dos outros papéis tem teste próprio.

### Mutantes
Registro do job 164968616905 (`mutação (specs do diff)`) do CI do PR; nenhum rodou nesta máquina:

```
forge-mutante: pedido=v052-brief-sem-pr-para-quem-nao-abre rev=de2f686d54c0 spec=274b4b546dae4b54b1b1b03242c5e4ffd0d2ac6f6568e4f9e0e11116d13944d2
SP-M1 · morreu · bin/forge-check:12323
SP-M2 · morreu · bin/forge-check:12323
SP-M3 · morreu · bin/forge-check:12323
SP-M4 · morreu · bin/forge-check:12715
SP-M5 · morreu · bin/forge-check:12726
```

`bin/forge-mutante --cobertura --base 667c9605e75cc226b213182509f6858be7d12703` (não roda mutante): a única condição mudada, `bin/forge-check:12323`, está coberta por SP-M1 a SP-M3. Ela não tem `and` nem `or`.

## Afrouxamento real
Não. Nenhuma recusa, trava ou prova exigida sai; a política do hook não muda. O brief deixa de dar a quem o hook recusa uma ordem que ele não cumpriria, e o pronto continua sendo o CI do PR no head.

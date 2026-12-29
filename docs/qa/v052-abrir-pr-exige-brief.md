---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-exige-brief
commit: c0b2b3f697ac788f53f09ec20689dba26f90785b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: abertura de PR exige o brief selado da branch (PR 1974, E900.864 e E900.873)

- ci: c0b2b3f697ac788f53f09ec20689dba26f90785b verde
<!-- run 52592942229 (headSha c0b2b3f69, success): suíte 3.12 (10 partes), teto de pulados, mutação das duas specs do diff e instalação em pass; catraca em pass; pendente só o marcador "bateria (espera parecer)" -->

## Parecer
Aprovado, na revalidação do delta de bebf574e1 a c0b2b3f69. Na varredura sem `--brief`, link, FIFO, arquivo acima do teto e pasta `briefs` que é link viram dúvida, que recusa: saída 1, sem chamar o `gh`.

afrouxamento real: não. O delta só acrescenta casos de recusa (link, inclusive para um brief comum, que antes era seguido; arquivo acima do teto, que antes era lido; pasta `briefs` que é link) e texto de orientação nas faltas. Não achei caso que antes recusava e agora abre. As asserções mudadas seguem com igualdade exata. O mutante que passou a apontar para `test_erro_do_sistema_na_leitura_recusa` continua com um teste que cai na base.

Não houve sonda própria nesta revalidação. Uma instância anterior do QA tentou um script de sonda, e o hook `R-CONFORMIDADE` o recusou. Por decisão técnica do pedido, ele não foi refeito por nenhuma ferramenta: as sondas do brief são os testes já commitados em `tests/test_abrir_pr_exige_brief.py`, lidos um a um antes de valerem como prova.

## O que cada teste prova (casos do brief)
| Caso | Teste | Prazo | Saída e código | Nada enviado |
|---|---|---|---|---|
| brief comum | `test_com_brief_selado_recusa_e_diz_qual_e_com_ele_abre`; `test_sem_brief_selado_de_codigo_para_a_branch_abre_com_aviso` | limite de 300 s; medidos 0,77 s e 1,58 s | sem `--brief`: 1 e linhas exatas; com ele ou sem brief selado: 0 | na recusa, nenhuma chamada ao `gh`; na abertura, uma, ao `gh` falso |
| link (para `/dev/zero`, para brief comum, quebrado) | `test_s2_link_recusa_no_prazo_sem_ler_o_destino` | limite de 60 s e 1 GiB; medido 0,40 s | 1 e a dúvida exata `é link simbólico` | nenhuma chamada ao `gh` |
| arquivo especial (FIFO sem escritor) | `test_s1_entrada_especial_sem_escritor_recusa_no_prazo` | idem; medido 0,17 s | 1 e `não é arquivo regular` | idem |
| arquivo grande (4 GiB, esparso) | `test_brief_acima_do_teto_recusa_no_prazo` | idem; medido 0,21 s | 1 e `passa de 1048576 bytes` | idem |
| pasta `briefs` que é link (destino presente e ausente) | `test_pasta_que_e_link_recusa_no_prazo` | idem; medido 0,36 s | 1 e `é link simbólico` | idem |

Os testes não comparam o `origin` antes e depois. Por leitura, o `forge-abrir-pr` não faz `git push`; o envio dele é o `gh pr create`, que os testes contam no `gh` falso.

## Critério, teste e resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: com brief selado, não abre sem citá-lo e diz qual | `test_com_brief_selado_recusa_e_diz_qual_e_com_ele_abre`, `test_outro_pedido_na_chamada_nao_contorna` | selo presente | passou |
| CA-2: sem brief, abre | `test_sem_brief_selado_de_codigo_para_a_branch_abre_com_aviso` | pasta de briefs ausente | passou |
| CA-3: brief de outra branch não conta | idem | nome da branch exato | passou |
| CA-4: brief sem selo não conta | idem | selo ausente | passou |
| CA-5: o que não se lê recusa | os quatro testes de prazo, `test_pasta_ou_brief_que_nao_se_le_recusa`, `test_pedido_que_nao_se_le_recusa`, `test_erro_do_sistema_na_leitura_recusa` | link, FIFO, teto, pasta, erro do sistema | passou |
| CA-6: dois briefs | `test_o_do_ultimo_selo_vem_primeiro_e_os_outros_sao_citados` | ordem do selo | passou |
| CA-7: listas de avisos só com o aviso novo | `tests/test_forge_abrir_pr.py`, sem mudança neste delta | comparação exata da lista | passou |

## Testes e prova
- `python3 -m unittest -v tests.test_abrir_pr_exige_brief tests.test_forge_abrir_pr`: `Ran 93 tests`, `OK`.
- Vermelho (`bin/forge-testes --vermelho bebf574e1 --modulos test_abrir_pr_exige_brief`; o head da rodada, 2f619ab9b, só soma um parecer ao c0b2b3f69):

```
vermelho: base=bebf574e14ad head=2f619ab9b472 módulos=test_abrir_pr_exige_brief (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v052-abrir-pr-exige-brief.md, docs/security/v052-abrir-pr-exige-brief.md
mantidos no HEAD: tests/mutantes/v052-abrir-pr-exige-brief-2.json, tests/mutantes/v052-abrir-pr-exige-brief.json, tests/test_abrir_pr_exige_brief.py
contagem: não prova (passa na base)=8; prova (asserção)=7; prova (exceção)=1
```

Os quatro testes de prazo caem na base (o do FIFO por exceção, os outros por asserção). Os 8 que passam na base guardam comportamento que o delta não muda.

- Mutação: a do CI, check `mutação (specs do diff)` em pass para as duas specs do pedido no c0b2b3f69; não rerrodada.
- `bin/forge-mutante --cobertura --base bebf574e1`: as duas condições Python mudadas (`bin/forge-abrir-pr:264` e `:277`) têm mutante declarado.

## Não verificado
- Pasta `docs` (acima de `briefs`) que é link: nenhum teste cobre. Por leitura, só o componente `briefs` é conferido como link.
- Arquivo especial além de FIFO e pasta (socket, dispositivo): nenhum teste cobre; do link para `/dev/zero`, só se prova a recusa do link.
- Fronteira exata do teto (1048576 bytes aceito, um a mais recusado): nenhum teste deste módulo cobre.
- Falta de permissão ao consultar a pasta `briefs`: nenhum teste cobre.
- Brief com CRLF, com BOM e sem cabeçalho: foram sondas da rodada 1, não refeitas neste head.

## Histórico: rodada 1 (E900.864), no commit 04668d84069c3799c21abd5d2d9f14f9a79505d5
Aprovado, sem achado. CI verde naquele head. O que segue vale para aquele commit; as mensagens das sondas S5 e S5b mudaram neste delta.

afrouxamento da rodada 1: não. A mudança só acrescentava uma recusa e um aviso.

Repositório descartável, origin local e gh falso dos testes. `origin` igual antes e depois; nenhum PR real.

| Sonda | Situação | rc | Chamadas do gh | Saída |
|---|---|---|---|---|
| S1 | sem brief | 0 | 1 | aviso de escopo não conferido e rascunho aberto |
| S2 | brief selado, sem `--brief` | 1 | 0 | `tem brief selado: passe --brief <arquivo>` |
| S2b | o mesmo, com `--brief` | 0 | 1 | rascunho aberto |
| S3 | brief de outra branch | 0 | 1 | aviso e rascunho aberto |
| S4 | brief sem selo | 0 | 1 | aviso e rascunho aberto |
| S5 | pasta no lugar de um `.md` de brief | 1 | 0 | `não consegui saber ...: IsADirectoryError` |
| S5b | link quebrado no lugar de um brief | 1 | 0 | `não consegui saber ...: FileNotFoundError` |
| S5c | bytes sem cabeçalho de brief | 0 | 1 | aviso e rascunho aberto |
| S6 | dois briefs selados, sem `--brief` | 1 | 0 | o do último selo, e o outro citado |
| S6b, S6c | dois briefs, `--brief` com um deles | 0 | 1 | rascunho aberto |
| S7 | brief com CRLF | 1 | 0 | recusa igual à S2 |
| S8 | brief com BOM | 1 | 0 | `não consegui saber ...: o brief não tem Pedido:` |

Leitura dos registros reais da máquina, sem escrever: a branch do PR achava o brief de código selado dela; uma branch sem brief não achava nada.

Prova da rodada 1: `Ran 88 tests`, `OK`; vermelho contra 0b21a2b236be, `prova (asserção)=11`; mutação das duas specs em pass no CI; cobertura sem condição descoberta.

## Limite observado, anterior a este diff
Com `--brief` apontando para o brief selado de outra branch, o PR abre (sonda da rodada 1: rc=0, 1 chamada do gh). O comando não confere a branch do brief passado, e a descrição do PR já declara isso. A exigência deste item vale para a chamada sem `--brief`.

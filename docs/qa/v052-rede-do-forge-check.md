---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: a5b4d4833f7dc797b14f62a703aaa02efe178e47
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, rede do git do forge-check pela configuração do usuário (E900.101 e E900.113, PR 1743)

Volta sobre o parecer do commit 35f9e23. Intervalo julgado: o que `forge-check parecer delta` lista (`bin/forge_pareceres.py`, o fragmento, as specs de mutantes e os dois módulos de teste).

- ci: a5b4d4833f7dc797b14f62a703aaa02efe178e47 verde
  (check-runs do commit: suíte nas 10 partes, mutação nas 5 specs, instalação, teto de pulados e verificações longas com sucesso; a catraca vermelha é de rodada antiga, e a mais nova do mesmo commit está verde)

## Achados
- A1 (recomendado) bin/forge_pareceres.py:448 · com `protocol.allow=user` geral do usuário, o desvio do servidor, que a base seguia, agora não é seguido, e o `ls-remote` sai 128 sem nenhuma linha dizendo o motivo (medido); o fragmento declara a mudança, mas quem a encontra não sabe o que fazer

## Achados do parecer anterior
| Achado | O que aconteceu |
|---|---|
| A1 de 35f9e23: a lista fixa de protocolos vencia a restrição do usuário | Corrigido. Com `never` em http, arquivo ou ssh, pela chave do protocolo ou pela geral, o head volta a recusar e não chega ao servidor nem chama o comando de ssh; a exceção por protocolo segue valendo |
| A2 de 35f9e23: o aviso podia mostrar o meio do nome da chave | Corrigido. O aviso sai como `credential.(...).helper` e `remote.(...).uploadpack`, com o segredo de teste no nome (conta, barra na senha, subseção com pontos) |

## Afrouxamento
afrouxamento real: não. Contra a develop, nenhuma guarda, teste ou regra sai ou enfraquece. Nos casos em que o comportamento muda, o head recusa mais: a cópia já não reabre o protocolo que o usuário recusou (na base reabria) e, com `user`, o desvio não é seguido.

## Respostas do brief
Medido com o `git()` do forge-check nas três versões (base 7fefdd1, anterior 35f9e23, head), em repositório de brinquedo e servidor local.

| Pergunta | Resposta |
|---|---|
| Quem não restringe nada vê o mesmo de antes? | Sim: http, http com desvio 301, caminho local, `file://` e ssh dão o mesmo código, o mesmo número de pedidos e a mesma saída de erro nas três versões |
| `protocol.<nome>.allow=never` e `protocol.allow=never` | Recusa como na base, do usuário, do `GIT_CONFIG_*` ou da cópia; zero pedidos |
| `never` geral com exceção | A exceção passa, como na base |
| `user` | O endereço pedido segue funcionando. Com desvio: http próprio em `user` já falhava na base; `user` geral passava na base e agora falha (A1) |
| A mensagem de falha diz o que fazer? | Para chave definida na cópia, sim: diz a parte fixa do nome e como passá-la para a config do usuário. Para a restrição do próprio usuário não há linha, como na base, salvo o caso novo do A1 |
| Cada guarda tem mutante? | Sim: `forge-mutante --cobertura --base 35f9e23` lista as linhas mudadas como cobertas, e as specs 3, 4 e 5 passaram no CI deste commit |
| Cada mutante cai pelo motivo certo? | Por leitura, cada um aponta um teste cuja asserção olha a guarda. O tipo de morte não foi conferido: o log do CI não está na rede liberada e o `forge-mutante` local recusou rodar (CPU estrangulada) |

## Critério → teste → resultado
| Critério | Teste (`RedeDoUsuario`, salvo indicação) | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.101: protocolo recusado segue recusado | `test_protocolo_proibido_segue_proibido` | usuário, ambiente, cópia, maiúsculas, valor desconhecido e sem valor | passou |
| E900.101: a chave do protocolo vence a geral | `test_chave_do_protocolo_vence_a_geral` | exceção que não vale para arquivo | passou |
| E900.101: desvio para protocolo recusado | `test_desvio_para_protocolo_proibido` | nenhuma conexão ao destino | passou |
| E900.101: `user` não segue desvio | `test_protocolo_so_do_usuario_nao_segue_desvio` | chave por URL, geral e da cópia | passou, ressalva A1 |
| E900.101: aviso só com a parte fixa | `test_aviso_so_na_falha_e_so_com_o_nome_da_chave` | conta, barra na senha, nome repetido | passou |
| E900.101: lista entregue ao git | `GitLidoSemProgramaDaCopia` (dois casos) | lista vazia vira `none` | passou |

## Cenários e resultado real
- **Testes do diff:** `tests.test_git_neutro.RedeDoUsuario` e `tests.test_forge_pareceres.GitLidoSemProgramaDaCopia`: 64 testes, OK.
- **Custo:** o comando de rede segue com uma única leitura de config a mais, agora com mais padrões na mesma chamada.
- **Git medido:** 2.53.0; outra versão não foi medida.

## Vermelho antes do verde
`bin/forge-testes --vermelho 35f9e2363935a76f464d23892fe5a53f8c535485 --modulos test_git_neutro.RedeDoUsuario,test_forge_pareceres.GitLidoSemProgramaDaCopia`, rodado no head de código mais commits de parecer:

```
vermelho: base=35f9e2363935 head=32a598dcea50 módulos=test_git_neutro.RedeDoUsuario,test_forge_pareceres.GitLidoSemProgramaDaCopia (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-rede-do-forge-check.md, docs/qa/v052-rede-do-forge-check.md, docs/reviews/v052-rede-do-forge-check.md, docs/security/v052-rede-do-forge-check.md
contagem: não prova (passa na base)=57; prova (asserção)=7
```

Os 7 que provam são os casos novos ou mudados acima; nenhum cai no head.

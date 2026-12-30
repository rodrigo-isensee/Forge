---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-leitor-2
commit: 21d83163ec98dc0d2b78cb0812ba09d5704d35f9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, os leitores fora do forge-check leem as provas arquivadas (E900.1236, PR 2024)

Corte 1, parte 2. Base `d90c6f763d1f48b901024f106dec59d053b38dc2`. Nada é movido pelo PR.

- ci: 21d83163ec98dc0d2b78cb0812ba09d5704d35f9 verde
Lido por `gh pr checks 2024`: suíte nas 10 partes, instalação, catraca (conferência) e a spec de mutação do diff verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

afrouxamento real: sim
Motivo: até o corte 2 entrar, a parte arquivada conta como prova sem a proteção contra edição à mão que o pedido tem, agora também no hook `agentes` (encerra o agente com a conferida lida da parte), em `voltas`, `metricas`, no placar e na busca de commits do `forge-fechar`. É provisório, está declarado no título do PR e decidido pelo dono.

## Achados

- A1 (recomendado) bin/forge-fechar:3037 · sem o `forge_check_provas.py` ao lado, para com traceback do Python e "motivo acima"; mostra o arquivo que falta e diz que nada foi aberto, mas não diz o que fazer (usar uma cópia completa). Só ocorre em cópia incompleta.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com parte, os números batem com os de antes | CT-01, `ForaDoForgeCheck`, `NoHook`, `NoFechamento` | registro grande em 3 partes | passou |
| Sem parte, igual a antes | CT-02 | pedido sem referência | passou |
| Parte ausente, vazia, ilegível ou trocada diz o motivo, sem número calado | CT-03, CT-04 | arquivo ausente, vazio, pasta, link, sha256 | passou |
| `forge-fechar` sem o leitor ao lado para com mensagem que resolve | CT-05 | cópia incompleta | passou com ressalva (A1) |
| Nenhum controle mais fraco | linha `afrouxamento real:` | escrita à mão da parte | não atendido até o corte 2 (declarado) |

Acessibilidade e permissão de usuário: n/a (ferramenta de linha de comando). A rodada foi como root, então a parte sem permissão de leitura não foi testada; a ilegibilidade foi provocada por pasta e por link no lugar do arquivo.

## Cenários e resultado real

### CT-01: antes e depois de separar (prova central)
Cópia descartável de um registro grande em uso (684843 bytes), com os briefs e o quadro dele; `HOME` falso. 2725 linhas do `## Histórico` foram para 3 partes (o pedido ficou com 210247 bytes). O original só foi lido.

| Leitor | head, antes == depois | sem parte, base == head | base, com parte |
|---|---|---|---|
| `voltas --pedido` (voltas=44 review=31 qa=28 seguranca=32 devops=1 selos=1240) | igual | igual | difere |
| `metricas --json` | igual | igual | difere |
| `forge-placar --json` | igual | igual | difere |
| hook `agentes` (1263 selos, 1247 com conferida) | igual | n/a | vê 0 conferidas |
| `forge_check_provas.py` em modo script | byte a byte | n/a | n/a |

Texto expandido idêntico ao original. A coluna da base mostra que a comparação é sensível.

### CT-02: sem parte arquivada
Coberto na coluna "base == head" acima (rc, stdout e stderr iguais nos três comandos).

### CT-03: parte ausente, vazia, pasta, link ou trocada (parte 2 de 3)
| Leitor | Resposta em todos os cinco estados |
|---|---|
| `voltas` | rc=0; `voltas=nao-medido` em todas as origens, aviso com a parte, o motivo e o sha256 esperado |
| `forge-placar` | rc=2, sem saída; `não li <pedido>: parte arquivada ...` |
| hook `agentes` | `ParteInvalida` com o mesmo motivo; o teste `NoHook` confirma o agente ativo e uma linha no `erros.log` |
| `metricas` (ausente e trocada) | rc=0, o pedido sai da conta (itens=0, pedidos=0), com aviso no stderr, como já ocorre com pedido ilegível |

### CT-04: total com o quadro inteiro
`voltas` sem `--pedido`: com a parte íntegra, `pedidos=1046 voltas=274`; com ela ausente, `pedidos=1045 voltas=230 nao-medidos=1`. A diferença é a do pedido que não abriu, e o total a anuncia.

### CT-05: forge-fechar sem o leitor ao lado
Com o arquivo do pedido: rc=1, nenhuma chamada ao `forge-check` nem ao `gh`, nada buscado. Saída real:
```
FileNotFoundError: [Errno 2] No such file or directory: '<cópia>/bin/forge_check_provas.py'
forge-fechar: parou antes do passo 1: não li o pedido p1 com as provas arquivadas (motivo acima); nada foi aberto nem buscado
```
Sem o arquivo do pedido, o leitor não é chamado e a rodada segue como antes (no cenário, parou adiante por faltar outro auxiliar na cópia de mentira).

## Testes, vermelho e mutantes
- `tests.test_fechar_diz_o_que_houve`, em quatro grupos de classes por causa do limite de tempo por comando: 7, 17, 16 e 6 testes (46), todos `OK`.
- `tests.test_provas_arquivadas`: os 35 passam no head, pela rodada do vermelho (`rc=0`, como root):
```
vermelho: base=d90c6f763d1f head=21d83163ec98 módulos=test_provas_arquivadas (restrito por --modulos)
ForaDoForgeCheck.test_metricas · H=ok · B=falha · prova (asserção)
ForaDoForgeCheck.test_placar · H=ok · B=falha · prova (asserção)
ForaDoForgeCheck.test_voltas · H=ok · B=falha · prova (asserção)
ModoScript.test_com_a_parte_sai_o_pedido_inteiro · H=ok · B=falha · prova (asserção)
ModoScript.test_pedido_ausente_diz_o_motivo · H=ok · B=falha · prova (asserção)
ModoScript.test_sem_referencia_sai_byte_a_byte · H=ok · B=falha · prova (asserção)
NenhumLeitorFicaParaTras.test_nenhum_leitor_novo_abre_o_pedido_direto · H=ok · B=falha · prova (asserção)
NoFechamento.test_leitor_diferente_da_develop_conferida_nao_roda · H=ok · B=falha · prova (asserção)
NoFechamento.test_parecer_citado_na_parte_e_buscado · H=ok · B=falha · prova (asserção)
NoFechamento.test_parte_trocada_ou_ausente_para_sem_abrir_nem_buscar · H=ok · B=falha · prova (asserção)
NoHook.test_conferida_na_parte_encerra_e_parte_invalida_mantem_o_agente · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=24; prova (asserção)=11
```
  Os 24 restantes exercitam o leitor da parte 1 ou a varredura, que já existiam na base ou não dependem do código revertido.
- `bin/forge-mutante --cobertura --base d90c6f763d1f48b901024f106dec59d053b38dc2`: as condições mudadas saem `coberta`; `bin/forge-fechar:3029` (declaração) e `:3035` (laço) saem `texto sem mutante` e não são guarda.
- A mutação não rodou aqui (máquina carregada, como manda o brief); vale o job `mutação (specs do diff)` deste head, `pass`. O log não foi lido, então não há saída do `forge-mutante` colada.
- Carga (`cpu.stat`, `cpu.pressure` não existe): durante a rodada, `nr_throttled` foi de 1694889 a 1701343. Nenhum resultado depende de tempo.

## Fora deste parecer
O corte 2 protege a parte e a referência; o corte 3 escreve. A mensagem da recusa sem instrução e a trava de versão já são achados do parecer da parte 1.

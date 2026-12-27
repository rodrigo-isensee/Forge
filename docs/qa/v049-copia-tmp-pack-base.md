---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-tmp-pack-base
commit: ae1269f638052dc413f3d045719ab077ac95f759
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, o tmp_pack velho sai também da base de objetos (E1.4121, PR 1835)

Veredito: aprovado. Algo que não é sobra velha do git pode sair da base? Não, no que foi exercitado. Alguma cópia muda de destino? Não. O apagar só rodou em pasta descartável.

- ci: ae1269f638052dc413f3d045719ab077ac95f759 verde

`gh pr checks 1835`: suíte nas 10 partes, mutação (as 2 specs do diff), catraca, instalação, teto de pulados e bateria concluídos e verdes; pendente só `bateria (espera parecer)`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 sobra com mais de 1 dia sai da base | CT-1 | 3 dias | passou |
| CA-2 sobra nova fica | CT-1 | 23 h (o limite de 24 h é do teste de idade do PR, mesmo código) | passou |
| CA-3 sobra de fetch vivo fica | CT-1 | data de 3 dias com o arquivo aberto | passou |
| CA-4 base com trava ocupada fica | CT-2 | trava em outro processo | passou |
| CA-5 git fsck da base e de cópia que a usa passa depois | CT-1, CT-5 | alternates | passou |
| CA-6 o --seco diz e não apaga | CT-1 | retrato da base igual antes e depois | passou |
| CA-7 nada além da sobra velha sai | CT-3 | nome, pasta, tipo, links, `.novo` | passou |
| CA-8 nenhuma cópia muda de destino | CT-5 | programa da base contra o do head | passou |
| CA-9 a mensagem da fila recusada bate com o que aconteceu | CT-6 | com e sem sobra no `.lixo` | passou |

## Cenários e resultado real
Arnês dos testes do PR: HOME, estado e cópias temporários, `SANDBOX_RUNTIME` retirado só do ambiente desse arnês, e o programa vê só os processos do próprio teste.

- **CT-1, git de verdade:** três `git fetch` na base parados no meio do pack (um morto e envelhecido, um morto com 23 h, um vivo com 7 processos e data de 3 dias). O `--seco` disse o que tiraria e a base ficou igual. O `--apagar` tirou da base só a sobra do primeiro; a de 23 h ficou e a do vivo ficou com o aviso de arquivo aberto. `git fsck --full` rc 0 na base e numa cópia clonada com alternates para ela.
- **CT-2:** com a trava presa por outro processo, a sobra velha ficou, rc 0 e o aviso de que a base fica para a próxima passada.
- **CT-3:** 15 entradas velhas que não são a sobra (outros nomes temporários, `.keep`, nome curto ou comprido, o nome certo fora de `objects/pack` e na pasta `.novo`, link simbólico, dois links, diretório, FIFO): nenhuma saiu.
- **CT-4:** origin com byte que não é UTF-8: rc 0, sem traceback, e o principal foi limpo.
- **CT-5, destinos:** 6 cópias (limpa, suja, com commit só local, na branch `main`, e duas que dependem da base por alternates), rodadas com o `bin/forge-copia` de `67ba993b87e1` e com o do head: linhas de `--seco` e de `--apagar` iguais; só a sobra da base muda (fica na base antiga, sai no head). `fsck` rc 0 na base e nas cópias que ficaram. O origin desse cenário é local, sem rede, e o teste faz o programa tratá-lo como origin com base.
- **CT-6:** com a fila recusada, a mensagem diz "nenhuma cópia apagada", com a sobra já tirada na mesma rodada. Com resto no `.lixo`, a linha "terminei .lixo/..." sai antes: é a remoção de uma varredura anterior sendo concluída, e a saída o diz.

## Testes afetados, vermelho antes do verde e mutação
`python3 -m unittest tests.test_forge_copia_tmp_pack`: 30 testes, OK. Os demais módulos do `forge-copia` rodaram no CI.

```
vermelho: base=67ba993b87e1 head=ae1269f63805 módulos=test_forge_copia_tmp_pack (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-tmp-pack-base.md
BaseDeObjetos.test_a2_10_aberta_por_git_vivo_fica · H=ok · B=falha · prova (asserção)
BaseDeObjetos.test_a_trava_fica_na_mao_so_durante_a_limpeza_da_base · H=ok · B=falha · prova (asserção)
BaseDeObjetos.test_a_velha_sai_a_nova_fica_e_o_fsck_passa · H=ok · B=falha · prova (asserção)
BaseDeObjetos.test_seco_diz_sem_a_trava_e_no_sandbox_o_apagar_nao_tira · H=ok · B=falha · prova (asserção)
BaseDeObjetos.test_trava_ocupada_fica_para_a_proxima_passada · H=ok · B=falha · prova (asserção)
BaseDeObjetos.test_trava_que_nao_abre_so_avisa · H=ok · B=falha · prova (asserção)
FilaRecusada.test_nao_diz_que_nada_foi_apagado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=23; prova (asserção)=7
```

Mutação: não rodada à mão (brief: é a do CI); os dois jobs de mutação do diff estão verdes no head. O log deles não foi lido (o download foi negado pela rede do sandbox), então o parecer se apoia na conclusão do check. A lista de mutantes cobre as guardas mudadas; `forge-mutante --cobertura --base 67ba993b87e1581a270bfef78abb498ba43950ae`, rc 0, três condições mudadas, todas `coberta`.

## Não verificado
- O apagar numa base real e a contagem de `tmp_pack` velho fora do sandbox.
- A limpeza rodada de uma worktree ligada: o código não passa pela base nesse caso (nada sai).

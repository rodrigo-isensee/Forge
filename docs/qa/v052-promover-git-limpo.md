---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 7496a1b5136733bf59333a550b63216899c08152
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 4
data: 2026-12-30
---
# QA: v052, etapa E900.983 (PR 1987, volta 1)

Aprovado. Delta desde 41d82c314b2b72520a90c25b46445752a99707b2: a recusa nova para a promoção completa, o ensaio e a conferência de referência, e a promoção honesta segue com a mesma saída e o mesmo código.

- ci: 7496a1b5136733bf59333a550b63216899c08152 verde

afrouxamento real: não. O delta acrescenta uma recusa e separa a mensagem de falha da busca da mensagem de falha de leitura, com os mesmos códigos de saída. O teste que mudou em `tests/test_promover_homolog.py` passou a medir o stderr do processo; antes media um campo que o script deixa sempre vazio. Na spec de mutantes anterior, só o trecho renomeado mudou.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:98 · resto do achado anterior: a falha de leitura local agora diz como ver o erro do git; a falha da busca segue sem a causa.
- A2 (recomendado) scripts/promover-homolog.py:92 · segue aberto: a busca não usa GIT_SSH_COMMAND exportado no ambiente, como nas outras ferramentas, e nem a mensagem de falha nem o changelog avisam.
- A3 (recomendado) scripts/promover-homolog.py:80 · segue aberto: o script depende do bin/forge-check vizinho; avaliar incluí-lo onde o forge-fechar confere os bytes do auxiliar.
- A4 (recomendado) scripts/promover-homolog.py:110 · a conferência nova e a busca não partem do mesmo conjunto de configuração; o comportamento é o da versão anterior ao delta; detalhe no relatório do QA.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| recusa na promoção completa, no ensaio e na conferência de referência | CT-07 | com e sem `--homolog` | passou |
| a recusa vale para a chave em qualquer arquivo de configuração da cópia ou do usuário | CT-08 | local, include, include condicional, worktree, config do usuário, grafia, valor vazio ou ausente, um membro | passou |
| chave de nome parecido não é recusada | CT-09 | nomes vizinhos | passou |
| mensagem diz a causa certa | CT-10 | busca que falha, leitura local que falha | passou |
| promoção honesta com a mesma saída e o mesmo código | CT-11 | checks verdes, pendentes, vermelho, ausentes, sha inexistente, base fora do fluxo | passou |

## Cenários e resultado real
Repositório descartável, remoto local e `gh` falso; versão anterior (41d82c314b2b) e head lado a lado. Nenhuma promoção de verdade e nenhum grupo que inclua o próprio remoto.

- CT-07 e CT-08: dez formas de definir a chave, nos quatro modos: código 1, stdout vazio, nenhuma chamada ao `gh` e nenhum arquivo da cópia alterado (`.git` incluído). Na versão anterior a conferência de referência saía com 0. Worktree ligada também recusa. O comando que a mensagem manda rodar mostra o arquivo de origem.
- CT-09: código, stdout e stderr iguais aos da versão anterior.
- CT-10: busca para o remoto ausente pede para conferir rede, credencial e configuração; objeto ausente na cópia manda rodar o comando que falhou. Config ilegível para antes, com a mesma mensagem nas duas versões.
- CT-11: saída, stderr e código iguais nos quatro estados de checks, em seis formas de chamada.

## Vermelho antes do verde
```
vermelho: base=41d82c314b2b head=7496a1b51367 módulos=test_promover_git_limpo (restrito por --modulos)
revertidos à base: changelog.d/v052-promover-git-limpo.md, docs/promocao-integrador.md, docs/qa/v052-promover-git-limpo.md, docs/reviews/v052-promover-git-limpo.md, docs/security/v052-promover-git-limpo.md, scripts/promover-homolog.py
GitQueNaoRoda.test_leitura_local_que_falha_nao_culpa_a_rede · H=ok · B=falha · prova (asserção)
MesmoGit.test_grupo_com_o_nome_do_remoto_e_recusado_venha_de_onde_vier · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=2
```
Os sete restantes guardam o que a base do delta já tinha. Rodada como root.

## Suíte e mutação
- `tests.test_promover_git_limpo` local: 9 testes, OK.
- Suíte e mutação são as do CI no head: partes 1 a 10 e as cinco specs do diff em `pass`; só `bateria (espera parecer)` pendente.
- `forge-mutante --cobertura --base 41d82c314b2b`: as duas linhas de guarda mudadas estão cobertas e duas linhas da spec anterior saem isentas, com motivo; rc=0.

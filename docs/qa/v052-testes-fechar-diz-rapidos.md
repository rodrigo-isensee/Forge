---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-fechar-diz-rapidos
commit: 4a6c70ffa369985b203ffb88876250cf09921267
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, testes do forge-fechar que diz o que houve mais rápidos (PR 2091)

## Rodada 3: head com a develop (E900.1811)

Aprovado. O head novo só soma a develop ao head já aprovado tecnicamente, sem conflito. O bloqueante da rodada 1 segue resolvido, e a prova da mutação continua valendo.

- ci: 4a6c70ffa369985b203ffb88876250cf09921267 verde

Lido em `gh pr checks 2091` com o head do PR nesse sha: suíte nas 10 partes, catraca e teto de pulados verdes. Pendente só `bateria (espera parecer)`; os `skipping` são os jobs de push na develop e a cobertura informativa.

afrouxamento real: não. Contra a develop c354a155ea09ec18eeeac0bdd1fd8d2c50d20e7e, o PR muda só o apoio e um teste de `tests/test_fechar_diz_o_que_houve.py` e traz o fragmento de changelog; o patch-id é o mesmo de antes do merge. `bin/`, hooks, catraca e CI não mudam no PR.

### Delta 497c9dbf1c94..4a6c70ffa369

| O que conferi | Resultado |
|---|---|
| Árvore do head contra `git merge-tree --write-tree` dos pais (497c9dbf e c354a155) | iguais: a3440cc70a81fb53b8a062e1442fd906b86e415b, sem conflito |
| Blob de `tests/test_fechar_diz_o_que_houve.py` nos dois heads | igual: 4f19901f92a61e38625b9c392dcba20f0a595666 |
| Blob do fragmento de changelog nos dois heads | igual: b63ed5fa0758928a965293d296fe57458deb51cb |
| Patch do PR, antes e depois do merge | mesmo patch-id: 1f426ffa61e4e7174907ce3c12ffb903a5f02400 |
| Blobs das 3 specs e o alvo delas, `bin/forge-fechar` | specs iguais; o alvo não está no delta |
| Módulos `tests/test_fechar*` e apoios importados pelo teste | nenhum mudou no delta; o apoio novo da develop não é importado por ele |

### A mutação do CI continua valendo

Sim. As 3 specs trocam só `bin/forge-fechar`, que não mudou. A develop da rodada de prova (c5ed6a38467e) e o head novo não diferem em `bin/`, hooks, `.githooks/`, `.github/` nem `tests/catraca.py`, então os auxiliares que o teste executa, como o `forge-copia`, são os mesmos. No head, o check `mutação (specs do diff)` passa sem rodar mutante, porque o diff do PR não toca `bin/`: a prova é a da rodada 53242165652. Não rodei mutantes nem o módulo à mão; o módulo roda na suíte do CI do head.

### Bloqueantes da rodada 1

| Achado | Situação | Prova |
|---|---|---|
| Requisito sem prova: nenhum dos 46 mutantes das 3 specs rodou no head | resolvido | rodada 53242165652 do CI: 16, 14 e 16 mortos; specs, alvo e teste iguais no head novo |

### Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A cobertura não caiu | 3 specs `tests/mutantes/v052-fechar-diz-o-que-houve*.json` no CI | cada guarda do forge-fechar citada | passou: 46 de 46 (rodada 2, vale neste head) |
| 46 testes verdes, nenhum pulado | suíte do CI do head; rodada 1, 2 vezes no head e 2 na base | n/a | passou |
| O conserto da volta devolveu a prova do registro vazio | sonda S1 da rodada 1 | registro vazio | passou (não repetido) |
| Roda com menos CPU | medida alternada da rodada 1 | n/a | passou (não repetido) |

## Rodada 2 (E900.1787): prova da mutação, head 497c9dbf

Aprovado naquele head; o texto não chegou a ser commitado e entra aqui. O head era o mesmo da rodada 1, com o CI verde fora o que esperava o parecer.

### Conferência da prova no CI

Registros dos jobs 164879896548 (spec 1), 164879896527 (spec 2) e 164879896563 (spec 3), relidos nesta rodada 3.

| O que conferi | Resultado |
|---|---|
| Mutantes mortos, ids distintos nos 3 registros | 46, contra 16, 14 e 16 declarados nas specs do head |
| Conclusão dos 3 jobs | success |
| Apoio de teste | os 3 dizem `tests/test_fechar_diz_o_que_houve.py · todos os mutantes entram` |
| Head da prova (bc8fefddc, PR 2097 de prova, fechado sem juntar) contra o head 497c9dbf | 1 commit à frente; o diff só acrescenta uma linha em branco no fim de cada uma das 3 specs |
| Hash da spec em cada registro | igual ao sha256 da spec mais uma linha em branco, nas 3 |

### O mutante que morreu por erro do teste

É o DQH-M19, da guarda sem rótulo do 2b (`bin/forge-fechar:2089`), trocada por um retorno sem parada. Não enfraquece a prova. O motivo vem da leitura do código e de uma demonstração à parte, porque o registro do CI não traz o traceback.

- O teste declarado (`test_patch_mudado_para_o_ensaio_com_a_frase_da_rodada_real`) roda o ensaio e a rodada real em dois `subTest` e só guarda a frase depois das asserções de cada um.
- Sob o mutante a parada some, as asserções dos dois `subTest` falham, a lista de frases fica vazia e a linha seguinte (`frases[0]`) levanta `IndexError`.
- O leitor de veredito do `forge-mutante` guarda um resultado por teste: o erro do teste pai apaga as falhas por asserção. Um caso mínimo fora da suíte dá a ordem `['falha AssertionError', 'falha AssertionError', 'erro IndexError']`.
- O trecho do teste não está no diff do PR, então a marca `(erro)` não nasce desta mudança. Não rodei o mutante na develop.

## Rodada 1 (E900.1758), reprovada por falta de prova, head 497c9dbf

Reprovou por falta de prova, não por defeito no código: nenhum dos 46 mutantes das 3 specs tinha rodado. O CI do head estava verde, e não houve afrouxamento por leitura e sondas.

### Achado da rodada 1 (resolvido na rodada 2)

- A1 (bloqueante) tests/test_fechar_diz_o_que_houve.py:72 · requisito sem prova: 0 dos 46 mutantes das 3 specs v052-fechar-diz-o-que-houve rodaram neste head (recusa por CPU estrangulada durante 60 min) e o check de mutação do CI passa vazio. Rodar as 3 specs com CPU livre; nenhum código a mudar.

### Sondas da rodada 1

- S1 · `git worktree prune` posto antes da recusa de `--repetida` numa cópia descartável · espera: o teste da opção interna cai no head e passa no anterior · obtido: head FAILED (failures=2); 447058dbc OK
- S2 · arquivos de `$ESTADO` lidos pelos dois `git` falsos contra a lista que os arma · espera: nenhum de fora · obtido: 20 nomes, nenhuma leitura sem casar

### Mutação na rodada 1

Não rodou: 0 de 46. Tentativas entre 23:24 de 01/01 e 00:24 de 02/01, todas com a mesma saída:

    forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado; tente de novo quando os processos deste container usarem menos CPU.

### Plano de testes

- Caminho feliz: os 46 testes do módulo passam no head, sem pulado.
- Bordas: rodada sem falha armada (git real) e com falha armada (git falso); arquivo que arma criado no meio da rodada (só `falha_estado`, lido pelo `gh` falso).
- Erros: asserção de ausência no registro que ficaria vazia sem o `git` que anota (S1).
- Permissões e acessibilidade: n/a (apoio de teste de ferramenta de linha de comando).

O vermelho do conserto é o de S1, feito à mão: o diff só muda teste.

### Medida alternada

Mesma máquina, 4 CPUs, uma rodada por vez, na ordem base, mudança, mudança, base. CPU é user mais sys. Carga pelo `cpu.stat` do cgroup: períodos estrangulados entre 98% e 100% em cada rodada.

| Par | CPU base | CPU mudança | Redução | Parede base | Parede mudança |
|---|---|---|---|---|---|
| 1 | 119,8 s | 102,7 s | 14% | 239 s | 267 s |
| 2 | 124,2 s | 102,8 s | 17% | 416 s | 329 s |

Média de CPU: 16% a menos. A redução se confirma, na ponta baixa da faixa declarada (15% a 22%); o par 1 ficou um ponto abaixo. A parede não serve de prova com essa carga: no par 1 a mudança demorou mais.

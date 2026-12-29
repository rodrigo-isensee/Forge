---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-une-principal
commit: 1ac21be9c23d76a2588ec90b793a2152892082e5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052 E900.599, as dependências se unem primeiro ao principal (PR 1926)

Aprovado, sem achado. Num projeto fictício, com a irmã de blocos soltos, a segunda cópia sozinha passou de 411,8 para 29,8 MB próprios nas dependências. Com todas as cópias criadas pelo próprio `forge-copia` (irmã já unida ao principal), antes e depois dão o mesmo número: o ganho aparece quando a irmã não foi unida ao principal.

- ci: 1ac21be9c23d76a2588ec90b793a2152892082e5 verde

Check-runs do sha, lidos uma vez: concluídos com sucesso ou pulados, incluídas as 10 partes da suíte, a catraca e `mutação (specs do diff) (tests/mutantes/v052-copia-une-principal.json)`; só `bateria (espera parecer)` pendente.

afrouxamento real: não. O diff só troca a ordem de duas fontes que já existiam. A união continua passando pela chamada do kernel que compara antes de unir, sem seguir link, só com leitura da fonte, com os mesmos tetos, sem gravar marca e sem dispensar a instalação. Muda quem fica sem tempo se os 60 s acabarem: agora a irmã, e isso só custa disco.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o principal é a primeira fonte e a irmã só recebe o que sobra | `test_o_principal_e_a_primeira_fonte...`, `test_so_o_que_difere_do_principal_vai_a_irma`, `test_com_o_principal_igual_a_irma_nao_une_nada`, ensaio | principal igual e principal diferente | passou |
| CA-2: métrica da etapa, a segunda cópia sozinha abaixo de 110 MB | ensaio, cenários 1 e 2 | irmã solta e irmã unida | passou: 29,8 MB |
| CA-3: nenhum byte muda em cópia alguma | ensaio (sha256 de principal, irmã e nova), `U1NaIrma` a `U7NaIrma` | link, fifo, outra montagem, byte trocado | passou |
| CA-4: apagar uma cópia não estraga nem engorda as que ficam | ensaio, cenários 1 e 2 | apagar irmã, a mais nova e as dependências do principal | passou, ver a ressalva abaixo |
| CA-5: principal sem dependências, a irmã une tudo, com um aviso | `test_o_principal_sem_as_dependencias_deixa_tudo_para_a_irma`, ensaio cenário 3 | fonte ausente | passou |
| CA-6: teto estourado no principal deixa a irmã sem vez | `test_o_teto_estourado_no_principal_deixa_a_irma_sem_vez` | relógio em 61 s | passou |
| CA-7: a escolha da irmã não muda (lockfile, nível, projeto, estragada) | testes de `NoInstalar` ajustados para a ordem nova | um e dois níveis, outro lockfile | passou |

Permissão, teclado e acessibilidade: `n/a` (linha de comando, sem tela e sem papel de usuário).

## Cenários e resultado real

`python3 -m unittest tests.test_forge_copia_unir_deps`: `Ran 53 tests in 10.374s`, `OK`, nenhum pulado. Os demais módulos e a mutação ficaram com o CI.

**Ensaio com o kernel de verdade**, em projeto fictício numa pasta temporária da mesma partição (XFS) das cópias, apagada ao fim: 8000 arquivos, 411,8 MB ocupados nas dependências, o principal com cerca de 7% diferentes (metade ausentes, metade com o mesmo tamanho e outro conteúdo). Antes é o `bin/forge-copia` da base `1080c598`, depois o do `1ac21be9`, os dois com `clone --instalar` e uma stack fictícia. Números em MB (1 MB = 1.048.576 bytes) de blocos físicos lidos por FIEMAP nas dependências.

"Fora do principal" é o que a cópia guarda e o principal não tem: o que ela ocuparia a mais sozinha. "Sem partilha" é o que nenhum outro arquivo divide com ela naquele momento.

| Cenário 1: irmã `a` com os blocos soltos | Antes | Depois |
|---|---|---|
| nova `b`: fora do principal / sem partilha | 411,8 / 0,0 | 29,8 / 0,0 |
| irmã `a`: sem partilha, antes de `b` e depois | 411,8 e 0,0 | 411,8 e 382,0 |
| total físico (principal, `a`, `b`) | 808,7 | 808,7 |
| apagada `a`: `b` sem partilha / total | 411,8 / 808,7 | 29,8 / 426,8 |
| sha256 de principal, `a` e `b` | intactos | intactos |

| Cenário 2: `a`, `b` e `c` criadas pelo `forge-copia` | Antes | Depois |
|---|---|---|
| três vivas: cada uma fora do principal / sem partilha | 29,8 / 0,0 | 29,8 / 0,0 |
| total físico | 426,8 | 426,8 |
| apagada `b`, a do meio: `a` e `c` sem partilha / total | 0,0 / 426,8 | 0,0 / 426,8 |
| apagada `a`: `c` sem partilha / total | 29,8 / 426,8 | 29,8 / 426,8 |
| apagadas as dependências do principal: `c` sem partilha / total | 411,8 / 411,8 | 411,8 / 411,8 |
| conteúdo das que ficaram | intacto | intacto |

| Cenário 3: principal sem dependências, irmã solta | Antes | Depois |
|---|---|---|
| `b` fora do principal / total | 411,8 / 411,8 | 411,8 / 411,8 |
| apagada `a`: `b` sem partilha / total | 411,8 / 411,8 | 411,8 / 411,8 |
| aviso | `união parcial (a fonte ou a cópia não abre)` | o mesmo |

**Ressalva do CA-4:** em nenhum passo o total físico subiu ao apagar. O que sobe é o "sem partilha" da cópia que fica (de 0,0 para 29,8 MB quando ela passa a ser a única dona do que difere do principal): o bloco já existia e só deixou de ser dividido.

**Limite do que medi:**
- projeto fictício, com tamanhos e proporção de diferentes escolhidos por mim; não medi cópia real;
- só a pasta das dependências, sem inodes e entradas de diretório (o PR estima 512 B por entrada, perto de 4 MB aqui, o que explica os 34,2 MB dele contra os meus 29,8);
- apaguei as pastas direto, sem passar pelo `forge-copia limpar`;
- não medi o principal reinstalado depois das cópias;
- tempo não julgado: a máquina estava carregada (loadavg de 32 no início e 22 no fim, que é do nó e não vale como janela), e a mesma união variou de 6,5 a 51,7 s. Os 51,7 s foram na ordem antiga, perto do teto de 60 s.

## Vermelho antes do verde

`bin/forge-testes --vermelho 1080c5980647d9f0563d78258cd94696ee9f39fa --modulos test_forge_copia_unir_deps`; das 42 linhas `não prova (passa na base)`, omitidas, colo só o total.

```
vermelho: base=1080c5980647 head=1ac21be9c23d módulos=test_forge_copia_unir_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-une-principal.md
mantidos no HEAD: tests/mutantes/v052-copia-une-principal.json, tests/test_forge_copia_unir_deps.py
NoInstalar.test_a_irma_que_some_ou_vira_link_depois_da_escolha_nao_derruba · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_irma_trocada_por_link_ou_estragada_nao_serve · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_irma_um_nivel_abaixo_serve_dos_dois_lados_e_dois_niveis_nao · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_worktree_tambem_une_as_dependencias · H=ok · B=falha · prova (asserção)
NoInstalar.test_com_o_principal_igual_a_irma_nao_une_nada · H=ok · B=falha · prova (asserção)
NoInstalar.test_no_projeto_a_irma_e_a_da_pasta_das_copias_dele · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_principal_e_a_primeira_fonte_e_o_unido_nele_nao_volta_na_irma · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_principal_sem_as_dependencias_deixa_tudo_para_a_irma · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_teto_estourado_no_principal_deixa_a_irma_sem_vez · H=ok · B=falha · prova (asserção)
NoInstalar.test_so_o_que_difere_do_principal_vai_a_irma · H=ok · B=falha · prova (asserção)
NoInstalar.test_vale_a_mais_nova_de_mesmo_lockfile · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=42; prova (asserção)=11
```

## Mutantes

A linha de guarda mudada no diff é uma (`unir_deps`), e a spec `tests/mutantes/v052-copia-une-principal.json` declara os dois jeitos de quebrá-la (a ordem antiga de volta e a irmã fora da lista). `bin/forge-mutante --cobertura --base 1080c5980647d9f0563d78258cd94696ee9f39fa` saiu com 0: `base=1080c5980647d9f0563d78258cd94696ee9f39fa mb=1080c5980647d9f0563d78258cd94696ee9f39fa rev=1ac21be9c23d76a2588ec90b793a2152892082e5`, sem condição descoberta. A rodada dos mutantes é a do CI (check `mutação (specs do diff)`, verde), por causa da carga; o log não foi lido.

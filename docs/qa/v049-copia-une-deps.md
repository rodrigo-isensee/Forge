---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-deps
commit: 0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049 E1.4342, a instalação própria divide blocos com a da cópia irmã (PR 1914)

Aprovado. Com dependências reais (443 pacotes, 24.978 arquivos, 511,7 MB), a cópia com irmã boa ficou com 0,0 MB próprios, e nenhum byte mudou em nenhum cenário. Fica um ponto baixo, só de ganho em disco (A1).

- ci: 0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc verde

Check-runs do sha: concluídos com sucesso ou pulados, incluídas as 10 partes da suíte, a catraca e as três specs de mutação do diff.

afrouxamento real: não. A irmã é uma fonte nova, escrita por outro agente, mas a união só passa pela chamada do kernel que compara antes de unir, não grava a marca do modelo e não dispensa o comando de instalação. Nenhuma recusa, teto ou defesa saiu. O mutante realinhado em `tests/mutantes/v049-copia-une-base.json` barra o mesmo que antes, e `tests/test_testes_tocados.py` só ganhou o módulo novo no mapa.

## Achados

- A1 (recomendado) bin/forge-copia:811 · Irmã mais nova incompleta vence a completa mais antiga. Reproduzido com o principal atrasado um pacote: 199,8 MB próprios, igual a não ter irmã; com a completa, 0,0 MB. Só perde ganho, sem mudar conteúdo.

## Critério → teste → resultado

O A1 segue o desenho (a primeira de mesmo lockfile, da mais nova para a mais velha). Ele aparece quando outra cópia está no meio da instalação e o principal está atrasado, e passa do limite de 50 MB que o PR usa como critério de reversão.

Critérios tirados da etapa E1.4190, da seção B do desenho e de "O que muda" no PR.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: a irmã é a primeira fonte e o principal cobre o resto | `test_a_irma_e_a_primeira_fonte...`, ensaio | principal atrasado | passou |
| CA-2: a mais nova de mesmo lockfile | `test_vale_a_mais_nova_de_mesmo_lockfile`, ensaio | outro lockfile mais novo | passou |
| CA-3: um nível abaixo serve, dois não | `test_a_irma_um_nivel_abaixo...` | 1 e 2 níveis | passou |
| CA-4: protegidas, lixeira e a própria ficam de fora | `test_as_protegidas_e_a_lixeira...` | cada nome em cada nível | passou |
| CA-5: irmã que não serve não derruba | `test_a_irma_trocada_por_link_ou_estragada...`, `..._que_some_ou_vira_link...`, ensaio | link, fifo, sem pasta, apagada no meio | passou; ver A1 |
| CA-6: depois da instalação e antes da espera | `test_a_uniao_vem_depois...`, `..._falha_ou_stack_sem_modelo...`, ensaio | instalação que falha | passou |
| CA-7: a união não dá confiança (U8) | `test_u8_...`, ensaio com irmã adulterada | marca forjada, arquivo a mais | passou |
| CA-8: teto de 60 s e de entradas na escolha | três testes de teto em `NoInstalar` | relógio e contagem | passou |
| CA-9: nenhum byte muda | `test_com_o_ioctl_de_verdade...`, ensaio | irmã reescrita durante a união | passou |

## Cenários e resultado real

`python3 -m unittest tests.test_forge_copia_unir_deps`: `Ran 49 tests in 12.914s`, `OK`, nenhum pulado.

**Ensaio com o kernel de verdade**, em repositório temporário no modo projeto: `forge-copia clone --instalar` do head, com `npm ci --ignore-scripts` sem rede, a partir do cache local. O principal estava um pacote atrás. "Próprios" é a soma, por FIEMAP, dos trechos sem o bit de compartilhado, só dos arquivos (sem inodes), medida depois de apagar a espera, que também divide blocos. O conteúdo foi comparado por sha256, modo e alvo de link com uma instalação separada (27.375 entradas).

| Cenário | Irmã escolhida | MB próprios | Entradas diferentes |
|---|---|---|---|
| sem irmã e sem dependências no principal | nenhuma | 511,7 | 0 |
| sem irmã, principal atrasado | nenhuma | 199,8 | 0 |
| com irmã completa | a completa | 0,0 | 0 |
| irmã mais nova adulterada (mesmo tamanho, arquivo a mais, marca forjada) | a adulterada | 0,0 | 0; sem marca na cópia |
| irmã mais nova de outro lockfile | a de mesmo lockfile | 0,0 | 0 |
| irmã mais nova incompleta (pacotes fora, arquivos truncados) | a incompleta | 199,7 | 0 |
| irmã mais nova com a pasta das dependências vazia | a vazia | 199,8 | 0 |
| irmã apagada no meio da união | a apagada | 199,8 | 0; rc=0 |
| 2.491 arquivos da irmã reescritos durante a união | a reescrita | 19,5 | 0 |
| espera ligada | a completa | cópia 0,0; espera 0,0 | 0 nas duas |

- A irmã, lida antes e depois (também mtime e tamanho), e o principal não mudaram pela união.
- Escrever depois na cópia nova não mudou a irmã nem o principal, e escrever na irmã não mudou a cópia nova.
- Todas as cópias saíram com código 0. A passada das dependências levou de 4,8 a 20,7 s, com a carga da máquina entre 19 e 40.

Não verificado: `pnpm` (não há nesta máquina) e a stack sem `modelo` com instalação real.

## Vermelho antes do verde

`bin/forge-testes --vermelho 9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2 --modulos test_forge_copia_unir_deps`, rc=0. Abaixo, o cabeçalho, as linhas de `NoInstalar` e a contagem; as demais linhas de prova (classes `...NaIrma`) foram omitidas.

```
vermelho: base=9464fd2f4bad head=0c3dfde8a79f módulos=test_forge_copia_unir_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-une-deps.md
NoInstalar.test_a_irma_e_a_primeira_fonte_e_o_unido_nela_nao_volta_no_principal · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_irma_que_some_ou_vira_link_depois_da_escolha_nao_derruba · H=ok · B=erro · prova (API ausente)
NoInstalar.test_a_irma_trocada_por_link_ou_estragada_nao_serve · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_irma_um_nivel_abaixo_serve_dos_dois_lados_e_dois_niveis_nao · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_uniao_vem_depois_dos_comandos_e_antes_da_espera · H=ok · B=falha · prova (asserção)
NoInstalar.test_a_worktree_tambem_une_as_dependencias · H=ok · B=falha · prova (asserção)
NoInstalar.test_as_protegidas_e_a_lixeira_nao_servem_em_nenhum_nivel · H=ok · B=falha · prova (asserção)
NoInstalar.test_com_o_ioctl_de_verdade_o_conteudo_e_o_da_instalacao · H=ok · B=erro · prova (exceção)
NoInstalar.test_falha_da_uniao_nao_muda_a_saida · H=ok · B=falha · prova (asserção)
NoInstalar.test_no_projeto_a_irma_e_a_da_pasta_das_copias_dele · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_lockfile_da_copia_que_nao_se_le_fica_so_com_o_principal · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_relogio_estoura_ja_com_as_irmas_na_mao · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_tempo_da_escolha_conta_no_teto_da_passada · H=ok · B=falha · prova (asserção)
NoInstalar.test_o_teto_de_entradas_vale_na_escolha · H=ok · B=erro · prova (exceção)
NoInstalar.test_sem_irma_nem_principal_a_copia_nasce_igual · H=ok · B=falha · prova (asserção)
NoInstalar.test_u8_a_uniao_com_irma_adulterada_nao_da_confianca · H=ok · B=erro · prova (exceção)
NoInstalar.test_vale_a_mais_nova_de_mesmo_lockfile · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=13; prova (exceção)=31
```

## Mutantes

Não rodados à mão, por ordem do brief: valem os checks `mutação (specs do diff)` do CI, verdes nas três specs. `bin/forge-mutante --cobertura --base 9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2`, rc=0:

```
base=9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2 mb=9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2 rev=0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc
spec editada · tests/mutantes/v049-copia-une-base.json
coberta · bin/forge-copia:790, 798, 803, 805, 807, 808, 814, 913, 917 e 984 · declarado, não provado
```

A terceira linha junta as dez linhas `coberta` da saída.

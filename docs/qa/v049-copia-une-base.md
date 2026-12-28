---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-base
commit: ca6c9f3866fb77641608a173f52a4870b4a55b8a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-28
---
# QA: v049 E1.4282, a cópia nova se une primeiro à cópia base (PR 1903)

Aprovado. A cópia nasceu completa e com código 0 em todos os casos, inclusive quando a `base` não serve. Ficam dois defeitos baixos, só de mensagem.

- ci: ca6c9f3866fb77641608a173f52a4870b4a55b8a verde

Checks do PR 1903 no `commit:`: concluídos e verdes, incluídas as 10 partes da suíte e as duas specs de mutação do diff; pendente só a espera dos pareceres.

afrouxamento real: não. A `base` é uma fonte nova, mas o caminho sai do código e a união só passa pela chamada que compara antes de unir; nenhuma recusa, teto ou defesa saiu. Os testes existentes não mudaram de asserção e os mutantes M29 e M32 só tiveram o trecho realinhado.

## Achados

- A1 (recomendado) bin/forge-copia:758 · De dentro de outra cópia e sem a `base`, sai "os blocos vêm só do repositório principal" e, na linha seguinte, "sem o repositório principal como fonte". A primeira não diz o que houve. Reproduzido; a cópia sai completa, código 0.
- A2 (recomendado) bin/forge-copia:750 · Com a pasta das cópias `wt` sendo um link e sem `base` nenhuma, sai "aviso: a cópia `base` é um link". O link é da pasta acima. Reproduzido; a cópia sai completa e a união segue com o principal.

## Critério → teste → resultado

Critérios tirados de "O que muda" no PR e da etapa E1.4194.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: `base` boa é a primeira fonte | `test_a_base_e_a_primeira_fonte_e_o_arquivo_unido_nela_nao_volta`, caixa `com-base` | de dentro da própria `base` | passou |
| CA-2: unido na `base` não volta; o resto vai ao principal | `DuasFontes` | só o começo unido, falha num arquivo | passou |
| CA-3: sem `base`, uma linha sem `aviso` | `test_base_ausente_link_ou_estragada...`, caixa `sem-base` | ausente | passou; ver A1 |
| CA-4: `base` por link não é fonte | o mesmo, caixa `base-por-link` | link | passou; ver A2 |
| CA-5: `base` sem `.git` próprio não é fonte | o mesmo, caixa `base-sem-git` | sem `.git`, `.git` por link, arquivo, fifo | passou |
| CA-6: a `base` recém-criada não é fonte dela mesma | `test_a_base_recem_criada_nao_e_fonte_dela_mesma`, caixa `base` | a própria | passou |
| CA-7: no projeto vale a `base` dele | `test_no_projeto_a_base_e_a_da_pasta_das_copias_dele` | `base` do Forge não serve | passou |
| CA-8: tetos somados e aviso que não se perde | `U6NaBase`, `DuasFontes` | 13 e 14 entradas, relógio | passou |
| CA-9: nenhum byte muda | `BaseUnir` (foto antes e depois), caixa `base-diferente` | mesmo tamanho, conteúdo diferente | passou |

## Cenários e resultado real

`python3 -m unittest -v tests.test_forge_copia_unir`: `Ran 70 tests in 9.303s`, `OK`, nenhum pulado.

Caixa-preta: `forge-copia clone --d2` do head, com um repositório mínimo de 5 arquivos e HOME descartável. Em cada caso a cópia foi conferida por `git status --porcelain` vazio e sha256 igual ao do principal.

```
== sem-base: rc=0 completa=True
    forge-copia: sem a cópia `base`: os blocos vêm só do repositório principal
== base: rc=0 completa=True
    forge-copia: a cópia nova é a própria `base`: os blocos vêm só do repositório principal
== com-base: rc=0 completa=True
    forge-copia: união de blocos: 5 arquivos
== base-diferente: rc=0 completa=True  (base intacta: True)
== base-sem-git: rc=0 completa=True
    forge-copia: aviso: a cópia `base` está sem um .git que seja pasta dela: os blocos vêm só do repositório principal
== base-por-link: rc=0 completa=True
    forge-copia: aviso: a cópia `base` é um link: os blocos vêm só do repositório principal
== sem-base-de-dentro-de-outra-copia: rc=0 completa=True
    forge-copia: sem a cópia `base`: os blocos vêm só do repositório principal
    forge-copia: aviso: união parcial (sem o repositório principal como fonte): 0 arquivos
== wt-por-link-sem-base: rc=0 completa=True
    forge-copia: aviso: a cópia `base` é um link: os blocos vêm só do repositório principal
```

Não medido: o ganho em MB. A máquina estava com carga de 19 a 25 em 4 CPUs, com o cgroup estrangulado na maior parte dos períodos; a medida do PR não foi repetida.

## Vermelho antes do verde

`bin/forge-testes --vermelho 8ba91a49d5efc642403cbed43390a9b51f69afd5 --modulos test_forge_copia_unir`, rc=0 (as linhas `H=ok · B=ok` foram omitidas):

```
vermelho: base=8ba91a49d5ef head=ca6c9f3866fb módulos=test_forge_copia_unir (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-une-base.md
tests.test_forge_copia_unir.DuasFontes.test_base_em_sistema_sem_suporte_nao_impede_o_principal · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_unir.DuasFontes.test_base_que_sumiu_ou_virou_link_nao_derruba_a_passada_nem_perde_o_aviso · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_unir.DuasFontes.test_o_unido_na_base_nao_volta_e_so_o_que_faltou_vai_ao_principal · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_unir.NoClone.test_a_base_e_a_primeira_fonte_e_o_arquivo_unido_nela_nao_volta · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_unir.NoClone.test_a_base_recem_criada_nao_e_fonte_dela_mesma · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_unir.NoClone.test_base_ausente_link_ou_estragada_segue_so_com_o_principal_e_uma_linha · H=ok · B=erro · prova (exceção)
tests.test_forge_copia_unir.NoClone.test_no_projeto_a_base_e_a_da_pasta_das_copias_dele · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_unir.U7NaBase.test_sistema_sem_suporte_encerra_na_primeira_chamada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=62; prova (asserção)=7; prova (exceção)=1
```

## Mutantes

Não rodados à mão, por ordem do brief: valem os checks `mutação (specs do diff)` do CI, verdes para `v049-copia-une-base.json` e `v049-copia-une-arvore-4.json`. `bin/forge-mutante --cobertura --base 8ba91a49d5efc642403cbed43390a9b51f69afd5`, rc=0: as linhas 750, 751, 753, 755, 757 e 820 de `bin/forge-copia` têm mutante declarado (M1 a M6 dessa spec).

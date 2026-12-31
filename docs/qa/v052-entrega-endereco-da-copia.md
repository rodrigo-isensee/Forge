---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-endereco-da-copia
commit: 4d0c371d517646cf3965ca1afdaa9e129348ac5f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, a entrega recusa a cópia com endereço de outro repositório (E900.1392, volta 1)

Aprovado. Os três bloqueantes da rodada anterior fecharam, o CI do head está verde e a leitura nova das `GIT_CONFIG_*` faz o que o brief pede nas formas do GitHub. Ficam três recomendados, que viram cartão.

afrouxamento real: não. Contra a develop e contra o head reprovado, a conferência só ganha recusas e nenhuma sai. `config_do_ambiente` lê o mesmo conjunto que o código lia no lugar. Nos testes, nenhuma asserção saiu: entraram casos e uma asserção, e a remoção da config de um caso só passou para dentro do bloco que simula a variável herdada.

- ci: 4d0c371d517646cf3965ca1afdaa9e129348ac5f verde

## Achados

- A4 (recomendado) bin/forge_pareceres.py:532 · fora de host/dono/repo o endereço é comparado como texto: em projeto, subgrupo ou porta com e sem .git, https e ssh, e file:// e caminho do mesmo repositório são recusados (reproduzido na rodada anterior); contorno: copiar o origin da principal.
- A5 (recomendado) bin/forge_pareceres.py:555 · principal sem origin e cópia apontando para ela é recusada com "copie o endereço do origin da cópia principal", que não existe (reproduzido na rodada anterior); a mensagem não diz o que fazer nesse caso.
- A6 (recomendado) bin/forge_pareceres.py:569 · em projeto com subgrupo ou porta, o insteadOf de ssh para https do mesmo repositório, vindo do ambiente, agora é recusado como "outro repositório" (reproduzido); no GitHub passa; contorno: gravar o mesmo origin https na principal e na cópia.

## Achados da rodada anterior

| Achado | Situação | Evidência no head |
|---|---|---|
| A1: teste alcançava o GitHub real | fechou | o teste troca o `origin` depois do selo; parte 4/10 e a mutação de `v0481-d2-no-brief-2.json` verdes no CI, que tem o GitHub ao alcance |
| A2: mapa de testes sem o manifesto | fechou | `COBRE` em `tests/test_selo_e_entrega.py`; parte 1/10 verde |
| A3: `clone --bare` sem a configuração | fechou | `remoto_sem_manutencao(outra)`; parte 6/10 verde |
| A4: formas fora de host/dono/repo | aberto, recomendado | o código da comparação só mudou de função |
| A5: principal sem origin | aberto, recomendado | a mensagem não mudou |

## Critério → teste → resultado

| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-7: ssh trocado por https pelo ambiente segue passando | `test_ambiente_que_leva_ao_mesmo_repositorio_segue_passando`; CT-09 sonda | mesmo repositório, outra forma | passou no GitHub e em projeto dono/repo; recusa com subgrupo e porta (A6) |
| CA-8: ambiente que leva a outro repositório é recusado | `test_ambiente_que_leva_o_origin_a_outro_repositorio_nao_grava` (`GIT_CONFIG_COUNT` e `GIT_CONFIG_PARAMETERS`); CT-10 sonda | `insteadOf`, `remote.origin.url`, `include.path` | passou; vermelho no head reprovado |
| CA-9: a recusa diz o que fazer | o mesmo teste (texto da mensagem) | endereço lido não sai na mensagem | passou |
| CA-10: a `GIT_DIR` herdada não troca a cópia lida | `test_config_que_nao_se_le_recusa_e_copias_sem_origin_sao_iguais` | variável `GIT_*` fora de `GIT_CONFIG_*` | passou |

Os critérios CA-1 a CA-6 da rodada anterior seguem com os mesmos testes, verdes no CI. Permissão e navegação por teclado: n/a (ferramenta de linha de comando).

## Cenários e resultado real

- CI do head (`gh pr checks 2039`): dez partes da suíte, três specs de mutação, instalação e `catraca (conferência)` verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- Delta: os dois merges da develop não têm resolução à mão (`git show --remerge-diff` vazio nos dois).
- Casos mudados, nesta cópia: os dois do ambiente, o da config ilegível, o do clone da área e o de `test_sem_worktree_com_o_head_no_forge_nao_cumpre`: `Ran 5 tests in 25.645s ... OK`.
- Vermelho antes do verde (`forge-testes --vermelho`, restrito aos dois testes novos pelo filtro):

```
vermelho: base=599948edf722 head=4d0c371d5176 módulos=test_selo_e_entrega (restrito por --modulos e pelo filtro -k 'test_ambiente_que')
tests.test_selo_e_entrega.Entrega.test_ambiente_que_leva_ao_mesmo_repositorio_segue_passando · H=ok · B=ok · não prova (passa na base)
tests.test_selo_e_entrega.Entrega.test_ambiente_que_leva_o_origin_a_outro_repositorio_nao_grava · H=ok · B=falha · prova (asserção)
```

O primeiro passa na base por ser guarda de não regressão.

- Mutantes (`forge-mutante --cobertura --base 599948edf7223efef14e55a6a21cd4a3354d47e8`): a condição nova de `bin/forge_pareceres.py:569` sai `coberta`, com um mutante que a desliga e outro que a força; a spec ainda muta a passagem das `GIT_CONFIG_*`, a exclusão da config do usuário e o filtro de `config_do_ambiente`. A prova é a do CI, verde.
- CT-09 e CT-10 (sonda em repositórios de teste, chamando `desvio_do_origin`):
  - passam: a sessão real desta máquina (com as suas `GIT_CONFIG_*`), ssh para https, https para ssh, usuário no endereço https e `pushInsteadOf` para outro host (não muda a busca que prova o envio);
  - recusados: outro dono, `include.path` com `insteadOf`, `GIT_CONFIG_PARAMETERS` na forma chave e valor e `GIT_CONFIG_COUNT` incompleto;
  - projeto em forja fora do GitHub, ssh para https pelo ambiente: dono/repo passa; subgrupo e porta 2222 passam sem a variável e são recusados com ela (A6).
- O módulo `tests/test_selo_e_entrega.py` inteiro não rodou aqui (máquina carregada); vale o CI.

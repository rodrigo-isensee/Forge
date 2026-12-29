---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: b1afe43697f3fb5ec207ca997c2408d9aa171c59
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049, volta E1.3979 sobre o estado da árvore (PR 1742, E1.4010)

- ci: b1afe43697f3fb5ec207ca997c2408d9aa171c59 verde

Dez partes da suíte, mutação das cinco specs do diff, teto de pulados, instalação, `bateria (pareceres)` e `catraca` com sucesso neste commit.

## Parecer
**Aprovado.** A volta fechou os quatro achados do parecer anterior (`d3a4f9400`): A1 e A4 por código, A2 e A3 por declaração no corpo do PR. Não achei bloqueante novo no delta.

As situações em que só a develop reprova seguem no PR, à espera da decisão do dono. A aceitação não é deste veredito, e o PR não pede rótulo nem merge (fora da 0.50.9).

## Achado por achado
Sonda própria: o mesmo repositório de brinquedo, lido por `estado_da_arvore` e `conferir_arvore` da develop (`2ded76de5`), de `d3a4f9400` e de `b1afe4369`.

| Achado anterior | Sonda | develop | `d3a4f9400` | `b1afe4369` | Situação |
|---|---|---|---|---|---|
| A1, `.gitmodules` ilegível | sintaxe quebrada já no HEAD; submódulo cheio, vazio e apagado | reprova | passa | reprova | fechado |
| A1, mesmo caso, erro de valor | `shallow`, `update`, `fetchRecurseSubmodules` e `path` sem valor; cheio e vazio | reprova | n/d | reprova | igual à develop |
| A1, submódulo apagado que a config passa a esconder | `diff.ignoreSubmodules=all` durante a suíte; cópia, worktree, subpasta | reprova | passa | reprova: `(git config)` | fechado |
| A2, filtro por processo que já falhava | cópia com e sem submódulo, worktree, subpasta | reprova (não sempre) | passa | passa | fechado por declaração: 1.ª linha da tabela do PR |
| A2, resposta do filtro muda por dado externo | chave fora do repositório; os mesmos lugares | reprova | passa | passa | fechado por declaração: 2.ª linha |
| A3, `core.hooksPath` sem valor | antes e durante; sem submódulo nos três lugares, e com submódulo | reprova | passa (com submódulo, durante: reprova) | igual a `d3a4f9400` | fechado: declarado, com a causa e os lugares que medi |
| A3, `core.quotePath` trocado | os mesmos | reprova | passa (com submódulo: reprova) | igual a `d3a4f9400` | fechado: idem |
| A4, recado sem o caminho | `.git` do submódulo sem objetos e pasta de trabalho desviada | reprova | "a leitura dos arquivos falhou" | "falhou em d/sub (submódulo sem repositório legível nele); conserte esse caminho e rode de novo" | fechado |

Bordas do delta, todas com o resultado esperado:

| Caso | Resultado neste commit |
|---|---|
| Árvore parada: submódulo cheio, vazio, apagado e sem; subpasta e worktree | passa |
| `.gitmodules` quebrado sem submódulo no índice | passa, como a develop |
| Valor inválido que o git tolera (`ignore`, `active`) | passa, como a develop |
| Conflito de merge no `.gitmodules`, submódulo vazio ou apagado, parado | passa, como a develop |
| Programa plantado (monitor, filtro, `diff.external`, `textconv`), submódulo vazio ou apagado | não roda (na develop roda) |
| Submódulo de nome com `:` ou `[]` e pasta apagada, parado | passa |

Fora dos achados: um commit feito durante a suíte que só retira do índice um submódulo de pasta vazia, sem tocar em `.gitmodules`, reprova aqui e passa na develop. É recusa a mais, num commit que muda o conjunto de submódulos, e não abri achado. O corpo do PR conta 37 mutantes; são 38 (8, 8, 8, 6 e 8 nas specs `-5` a `-9`).

## Critério → teste → resultado
Correção sem especificação de tela: os critérios são os itens do brief. Acessibilidade: n/a (sem interface).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 fechado | `test_gitmodules_que_o_git_nao_le_reprova_com_submodulo`, `test_submodulo_vazio_ou_apagado_que_passa_a_ser_escondido_reprova`, sonda | cheio, vazio, apagado | passou |
| A2 fechado | `test_falha_ou_resposta_do_filtro_com_a_config_igual_nao_e_vista`, sonda, corpo do PR | filtro que não roda | passou |
| A3 fechado | sonda, corpo do PR | config do usuário | passou |
| A4 fechado | `test_leitura_que_falha_reprova`, sonda | leitura que falha, com e sem caminho | passou |
| Árvore parada não reprova | `test_arvore_suja_e_parada_nao_reprova`, sonda | vazio, apagado, sem submódulo | passou |

## Testes, vermelho e mutantes
- `tests.test_controle_git_neutro`: 71 testes, OK.
- Vermelho, `forge-testes --vermelho d3a4f9400 --modulos test_controle_git_neutro`, rc=0 (o `head` é a ponta da branch, que só soma parecer ao commit revisado):

```
vermelho: base=d3a4f9400c5f head=25c8e0a5b77e módulos=test_controle_git_neutro (restrito por --modulos)
contagem: não prova (passa na base)=63; prova (asserção)=7; prova (exceção)=1
```

- Dos cinco testes novos, três falham no código anterior, como o PR diz.
- Mutantes: os cinco jobs de mutação do CI neste commit passaram; não rodei à mão (brief: vale o CI).
- Cobertura, `forge-mutante --cobertura --base d3a4f9400`: toda condição mudada tem mutante declarado.

## Não verificado
- A suíte completa (fica no CI).
- O orquestrador inteiro em cópia descartável, feito na rodada anterior: nesta, sondei as duas funções da conferência.
- Os 1400 casos do autor e os tempos de leitura do corpo do PR.
- Mudança na config do git do sistema e gancho por `hook.<nome>.event` (git 2.53 aqui).

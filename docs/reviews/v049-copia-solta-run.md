---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4040)

## Achados
- A5 (recomendado) bin/forge-copia:1208 · link sem alvo dentro do `.git` da cópia (sondei `.git/hooks/pre-commit`) segura a cópia, que antes saía, e a tela diz "arquivo sem leitura" e "devolva a permissão", o que não resolve. Reproduzido. Sugestão: mensagem que cite o link sem alvo

## Parecer
Aprovado. O A4 e o A3 da rodada anterior fecharam. O A5 é novo, erra para o lado seguro (a cópia fica) e não apareceu em nenhuma cópia real. Quem revisou não escreveu o código.

**Delta lido:** de 0c32f373dd56b14906a4a15f9e37f125ec188e93 a 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff, em `bin/forge-copia`, nos testes, nas specs de mutantes e no fragmento.

**A4 fechado.** Repeti as duas sondas sem o privilégio que ignora a permissão: `varrer --apagar`, devolver a permissão, `varrer --apagar` de novo.

| Sonda | Commit anterior | Agora |
|---|---|---|
| `dados/.git` sem leitura | vai ao `.lixo`, a 2ª rodada termina e o commit some | fica nas duas rodadas, commit intacto |
| `dados/.git/HEAD` sem leitura | apagada na 1ª rodada, o commit some | fica nas duas rodadas, commit intacto |

**A3 fechado.** Com padrão negativo no `.gitattributes` versionado, a cópia segue presa, mas a tela agora diz para corrigir o que o aviso aponta, cita o `.gitattributes` como exemplo e manda repetir a limpeza.

**A varredura prende cópia comum que hoje sai?** Não nos casos de projeto com dependências ou ambiente virtual. Comparei o `varrer --seco` do commit anterior com o de agora, em cópias que têm os seis registros:

| Cópia | Antes | Agora |
|---|---|---|
| limpa; só com bytecode; com pasta vazia; com `node_modules` só de pastas vazias e ignorada | sai | sai |
| `node_modules` ignorada com arquivo, com pacote que traz `.git`, ou como link | fica, por arquivo ignorado | igual |
| `.venv` ignorada, com e sem pacote editável que traz `.git` | fica, por arquivo ignorado | igual |
| `.git` aninhado legível ao lado de arquivo versionado | sai | **fica**, custo declarado no PR |
| link sem alvo dentro do `.git` da cópia | sai | **fica** (A5) |

A cópia com dependências instaladas já ficava antes, por ter arquivo ignorado; este PR não muda isso. Nas 59 cópias reais de `~/.forge-contrib/wt`, só lendo, a varredura nova não segurou nenhuma.

**Tempo.** Com a máquina carregada (carga perto de 30), numa árvore sintética de 200 mil arquivos: 0,17 a 0,19 s, contra 0,53 a 0,70 s do `git status` na mesma árvore. As 59 cópias reais somaram 1,08 s; a mais lenta levou 0,19 s. A árvore sintética tinha acabado de ser criada, com o disco em memória; a frio não medi. A `sujeira()` roda mais de uma vez por cópia apagada, e o custo se repete.

**Valor esperado trocado num teste antigo.** Em `test_s2_submodulo_depois_da_leitura_do_indice`, a troca está certa: o teste ainda exige que o filtro do submódulo não rode e que a cópia fique, e só mudou qual guarda a segura. A conferência posterior, que ele citava, segue exigida pelos testes do filtro, do include e da worktree na mesma classe.

**Testes.** Verdes na minha cópia: os 16 de `tests.test_forge_copia_gerados` e o teste antigo trocado (17 no total). No CI deste commit, os 20 mutantes das três specs `tests/mutantes/v049-copia-solta-run*.json` morreram, inclusive os das guardas novas (bin/forge-copia:1199, 1203, 1206, 1208, 1211 e 1272).

**Tamanho.** 57 adições e 13 remoções em `bin/forge-copia` no PR inteiro, dentro do limite de 150.

**Não verificado.** Na cópia que é worktree, a pasta de administração dela fica fora da varredura; o PR declara isso, e não sondei.

**Afrouxamento.** O rótulo `afrouxa-regra` espera as três revisões. Guardar e conferir a saída do `varrer --seco` novo segue como condição da instalação, não deste merge.

- ci: 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff verde

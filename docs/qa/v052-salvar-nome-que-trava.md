---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-salvar-nome-que-trava
commit: 626ff89b1a52aa1d0aac398f1f4a198c302e196f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052 E900.243, PR 1767 (código da E900.213)

**Aprovado.** Afrouxamento real: não.

- ci: 626ff89b1a52aa1d0aac398f1f4a198c302e196f verde

Lido nos check-runs do próprio sha, todos concluídos e sem falha, com as partes da suíte, a bateria e as duas specs de mutação.

## Achados
- A1 (recomendado) hooks/salvar.py:188 · com o conteúdo novo da pasta já preparado (git mv para dentro do próprio nome), o salvar.log diz 1 caminho de fora, mas o commit grava a remoção dele: 3 entradas no commit, "2 arquivo(s) salvo(s)". Nada se perde; só a contagem engana.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Arquivo que vira pasta: o resto é salvo e o registro diz | `test_arquivo_que_vira_pasta_nao_impede_o_resto`, `test_pasta_com_arquivo_no_indice_grava_a_remocao` | pasta vazia, só com ignorado, com repositório, escopo exato | passou |
| Ignorado retirado do índice: o resto é salvo, a retirada segue preparada e o registro diz | `test_ignorado_retirado_do_indice_segue_retirado` | pasta, espaço, acento, curinga | passou |
| Os dois juntos, ou sem mais nada a salvar | `test_so_o_ignorado_retirado_nao_faz_commit`, `test_de_fora_e_resto_igual_ao_ultimo_commit`, sondas 3 a 6 | lista vazia | passou |
| Caso comum igual ao da develop | `test_trabalho_comum_segue_salvo`, `test_o_que_o_git_aceita_segue_salvo`, sonda 7 | novo, mudado, apagado, renomeado, modo, link | passou |
| Rápido e sem travar a sessão com o git em erro | `test_so_pergunta_dos_ignorados_com_candidato_e_para_no_erro`, sondas de erro e de tempo | prazo de 50 s | passou |

## Cenários e resultado real
O hook inteiro rodou em repositórios descartáveis, com as árvores de `origin/develop` (1fe388be, mesmo `hooks/salvar.py` da base) e do head. Escopo `hooks/, docs/a.md`.

| Sonda | develop | head |
|---|---|---|
| 1. vira pasta, com resto | erro no `commit`, nada salvo | resto salvo, "1 caminho(s) de fora" |
| 2. ignorado retirado, com resto | erro no `add`, nada salvo | resto salvo, retirada preparada, "1 caminho(s) de fora" |
| 3. os dois, com resto | erro, nada salvo | resto salvo, "2 caminho(s) de fora"; na 2ª parada, "nada salvo; 2 caminho(s) de fora", sem commit |
| 4 a 6. os dois, ou um só, sem resto | erro | nenhum commit, "nada salvo; N caminho(s) de fora" |
| 7. novo preparado, mudado, apagado, `git mv`, troca de nome no disco, `git rm`, modo, link, pasta removida, nomes com espaço e acento | 11 arquivos | os mesmos 11, mesma árvore |
| pasta que vira arquivo; `git add -N` | salvo | igual |
| nomes difíceis (acento, byte fora do UTF-8, colchete, hífen e dois-pontos no começo), link solto ignorado | erro, nada salvo | resto salvo, 11 de fora, índice preservado |

O registro diz quantos ficaram de fora e o motivo genérico, sem os nomes; é o que o critério pede.

**Mudança de comportamento, sem defeito.** Arquivo novo já preparado que vira pasta com conteúdo não rastreado: a develop gravava o não rastreado no commit; o head o deixa de fora e conta o caminho, como manda a regra do hook para não rastreado.

**Git em erro.** Pergunta dos ignorados com saída 128, `ls-files -s` e `status` com 128, `index.lock` presente e índice corrompido: saída 0 do hook, nada no stdout, nenhum commit, uma linha no `erros.log`, em menos de 0,4 s. Com a pergunta dos ignorados parada, o hook encerrou em 50,24 s com o prazo no `erros.log`, abaixo dos 60 s do `hooks.json`.

**Tempo.** 4000 arquivos mudados: 2,59 s na develop e 2,81 s no head (uma medida de cada, sem tratar a diferença como sinal). 4000 mudados, 4000 retirados e 4000 virando pasta: 3,02 s no head, com o resto salvo; a develop levou 9,51 s e não salvou.

## Vermelho antes do verde
`bin/forge-testes --vermelho 555c989ee9228b04b39e1f0538949f7add78dc49 --modulos test_salvar_git_neutro` (linhas dos que provam e a contagem):

```
revertidos à base: changelog.d/v052-salvar-nome-que-trava.md, docs/reviews/v052-salvar-nome-que-trava.md, hooks/salvar.py
test_arquivo_que_vira_pasta_nao_impede_o_resto · H=ok · B=falha · prova (asserção)
test_de_fora_e_resto_igual_ao_ultimo_commit · H=ok · B=falha · prova (asserção)
test_ignorado_retirado_do_indice_segue_retirado · H=ok · B=falha · prova (asserção)
test_pasta_com_arquivo_no_indice_grava_a_remocao · H=ok · B=falha · prova (asserção)
test_so_o_ignorado_retirado_nao_faz_commit · H=ok · B=falha · prova (asserção)
test_so_pergunta_dos_ignorados_com_candidato_e_para_no_erro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=21; prova (asserção)=6
```

No head, `tests.test_salvar_git_neutro`: 27 testes, OK.

## Mutação
Lida no CI do sha revisado, sem rodada local: os dois jobs de `tests/mutantes/v052-salvar-nome-que-trava*.json` concluíram com sucesso. `bin/forge-mutante --cobertura --base 555c989ee9228b04b39e1f0538949f7add78dc49`: as linhas 147, 164, 166, 169, 171, 174, 188 e 189 de `hooks/salvar.py` saem `coberta`.

## Afrouxamento
Não há, contra a develop. O que o hook recusava por proteção segue igual (o caminho atrás de link continua passando pelo `add`, o escopo e a leitura literal dos nomes não mudam). O que passa a ser tolerado é só deixar de fora o caminho que derrubava tudo, e ele é contado no `salvar.log`. Nenhum teste existente mudou de asserção.

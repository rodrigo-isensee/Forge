---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-modelo-de-parecer
commit: 8f1d203fbb83baaec1a5f0c5d1a7ca6f7b0b1170
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, modelo de parecer de templates/projeto no hook (PR 2115, volta 2, E900.1942)

Veredito: aprovado. Os três bloqueantes da rodada 2 (A3, A4, A5) estão resolvidos, e também os do code review e da segurança. Nas sondas, toda linha que passou de recusada a aceita grava só o próprio modelo, ou falha sem gravar. Fica um recomendado, de teste.

afrouxamento real: sim. Passa a ser aceito gravar por comando o `_modelo.md` das quatro pastas de parecer de `templates/projeto/docs/`, que a base recusava. Não passa do que o dono decidiu em 30/12 15:24 (item 8): nas sondas, nenhum outro arquivo foi gravado por causa da exceção. As três formas são um subconjunto das quatro previstas na volta (o `cp` saiu).

- ci: 8f1d203fbb83baaec1a5f0c5d1a7ca6f7b0b1170 verde

## Achados
- A6 (recomendado) hooks/conformidade.py:5348 · o marcador do heredoc entre aspas não tem teste de recusa nem mutante: nenhum caso do arquivo de testes usa marcador sem aspas. O head recusa (S7). Acrescentar o caso.

## Bloqueantes anteriores
| Achado | Situação no head novo | Prova |
|---|---|---|
| A3 do QA (A1 do code review): forma de `printf` faz mais do que gravar | resolvido | `printf` saiu da lista; 20 linhas (quatro grafias, `>`, `>>`, `tee`, depois de `cd`) recusadas na base e no head, 16 delas aceitas no head anterior; `test_argumento_que_o_shell_avalia_recusa` |
| A4 do QA: linha grande passava do prazo do hook | resolvido | 4900 destinos no hook inteiro: 0,86 s no head e 0,87 s na base, prazo de 10 s; `test_custo_da_linha_grande` e `test_forma_decidida_uma_vez_por_linha` |
| A5 do QA (A3 do code review, A1 da segurança): grava arquivo além do modelo | resolvido | 7 linhas com arquivo a mais recusadas na base e no head, 6 delas aceitas no head anterior; `test_arquivo_a_mais_recusa` |
| A2 do code review (recomendado na segurança): retorno de carro | resolvido | 8 linhas recusadas na base e no head, 5 delas aceitas no head anterior; `test_retorno_de_carro_recusa` |
| A2 da segurança (recomendado): tempo da forma `mv` | resolvido | `mv` saiu; ` -f` repetido em 150 mil caracteres: recusa em 0,22 s |
| Link que leva ao modelo (achado do autor) | resolvido | link de arquivo e link de pasta escritos no caminho: 8 linhas recusadas na base e no head, aceitas no head anterior; `test_link_que_leva_ao_modelo_recusa` |
| Caso local da segurança: `mv` de um segundo nome de parecer para o modelo | resolvido | recusado na base e no head; aceito no head anterior |

Os casos da volta 1 (link e escrita na mesma linha, link físico, `mv` do modelo, `sed -i` com sufixo, trocas de pasta) seguem recusados nas três versões.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| As três formas gravam o modelo das quatro pastas | sonda diferencial; `test_formas_comuns_passam` | as quatro pastas | passou (40 de 40 aceitas no head, recusadas na base) |
| As mesmas formas em parecer de item seguem recusadas | sonda, 12 linhas | pasta de item | passou |
| A exceção vale só quando o que se grava é o próprio modelo | sonda diferencial com execução das aceitas | forma aceita | passou |
| O caminho escrito é o do modelo | `test_link_que_leva_ao_modelo_recusa` e sonda | link de arquivo e de pasta | passou |
| A decisão do hook cabe no prazo | medição no hook inteiro | linha grande | passou |

## A expressão de `so_grava_o_destino`, por classe
| Classe | O que o bash avalia nela |
|---|---|
| Caminho (`arq`), solto ou entre aspas | nada: não há `$`, crase, barra invertida, curinga, chaves, til nem parênteses; não começa com hífen |
| Argumento do `echo` (`dito`) | nada: aspas simples são literais; as duplas não aceitam `$`, crase nem barra invertida; solto só há letras, números e `_ . / + : @ , = % -`, sem hífen no começo |
| Corpo do heredoc | nada, porque o marcador é entre aspas; o corpo fecha na primeira linha igual ao marcador |
| Roteiro do `sed` | o shell não avalia nada (entre aspas simples, ou só caracteres seguros); o `sed` recebe uma troca `s/../../` com no máximo `g`, ou uma remoção por número, sem barra invertida nem quebra de linha |
| `cd <pasta> &&` | só o `cd`; a pasta segue a classe do caminho e não tem `..` |
| Brancos | espaço entre as palavras; espaço, tabulação e quebra de linha nas pontas; retorno de carro não é branco |

## Cenários e resultado real
Sondas em repositórios de mentira, um por caso, em pasta própria, com o hook da base (a58aeac44), do head anterior (488c545a7) e do head novo: 205 linhas. Toda linha aceita no head foi executada numa cópia descartável, com os arquivos comparados antes e depois. 60 linhas passam de recusada (base) a aceita (head): gravaram só o modelo, ou terminaram sem gravar (`sed` com roteiro inválido, troca sem ocorrência, heredoc vazio com `>>`). Também passa o `cd` por uma pasta que é link para `templates/projeto`: o arquivo gravado é o próprio modelo.

Ataques às três formas, sem achado: opção no `echo` solta, vazia ou entre aspas; `$'…'`; substituição, curinga, til e chaves; redirecionamento a mais, em qualquer ordem; segundo comando, atribuição e comentário; marcador repetido, com espaço, sem aspas ou duplo; `sed` com gravação, leitura, execução, dois comandos ou segundo arquivo; subida de pasta. O envio direto para a main segue recusado junto da escrita do modelo.

Tempo no hook inteiro, uma medição por vez, com limite de 10 s: 18 linhas de até 400 mil caracteres, em duas rodadas. Janela da segunda, no cgroup (`cpu.stat`; sem `cpu.pressure`): usage_usec 123965581855 para 123994034926; throttled_usec 76411219379 no início e no fim. A pior no head levou 3,2 s nas duas, num `cd` de caminho enorme, e terminou em recusa pelo prazo próprio do hook (1,6 s na base, também recusa). As demais ficaram abaixo de 1,2 s. A linha de 4900 destinos levou 0,67 s no head e 0,63 s na base na segunda. A função sozinha, em 9 entradas de 150 a 300 mil caracteres, levou no máximo 18 ms.

Teste do item com e sem a mudança desde o head anterior (`bin/forge-testes --vermelho 488c545a7ca646b5aec80d6ced46f240f85d9202 --modulos test_hook_modelo_de_parecer`, como root):

```
vermelho: base=488c545a7ca6 head=8f1d203fbb83 módulos=test_hook_modelo_de_parecer (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-modelo-de-parecer.md, hooks/conformidade.py
test_argumento_que_o_shell_avalia_recusa · H=ok · B=falha · prova (asserção)
test_arquivo_a_mais_recusa · H=ok · B=falha · prova (asserção)
test_custo_da_linha_grande · H=ok · B=falha · prova (asserção)
test_forma_decidida_uma_vez_por_linha · H=ok · B=falha · prova (asserção)
test_formas_comuns_passam · H=ok · B=falha · prova (asserção)
test_formas_que_sairam_recusam · H=ok · B=falha · prova (asserção)
test_link_que_leva_ao_modelo_recusa · H=ok · B=falha · prova (asserção)
test_opcao_recusa · H=ok · B=falha · prova (asserção)
test_retorno_de_carro_recusa · H=ok · B=falha · prova (asserção)
test_roteiro_que_faz_mais_que_trocar_texto_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=17; prova (asserção)=10
```

O prefixo `tests.test_hook_modelo_de_parecer.ModeloDeParecer.` foi tirado dos nomes. Os 17 que passam nos dois guardam o que já valia.

## Mutantes (registro do CI do PR)
Jobs `mutação (specs do diff)` do head, base a58aeac44e1ec42e23e999532f338f9726ae12a3: 22 de 22 morreram, nenhum sobrevivente.

```
M1884A M1884B M1884C M1884D M1884E M1920A M1920B M1920C M1920D M1920F · morreu
M1932A M1932B M1932C M1932D M1932E M1932F M1932G M1932H M1932I M1932J M1932K M1932L · morreu
```

`bin/forge-mutante --cobertura --base a58aeac44e1ec42e23e999532f338f9726ae12a3`: as duas linhas de condição Python mudadas (`hooks/conformidade.py:2725` e `:3783`) saem `coberta`. Nenhuma mutação rodou nesta máquina.

## Sondas
- S1 · casos da volta 1 · espera: recusa · obtido: recusa
- S2 · `printf` nas grafias da rodada 2 · espera: recusa · obtido: recusa
- S3 · modelo e outro arquivo, nas duas ordens · espera: recusa · obtido: recusa
- S4 · link que leva ao modelo, escrito no caminho · espera: recusa · obtido: recusa
- S5 · três formas no modelo das quatro pastas · espera: aceita, grava só o modelo · obtido: aceita; base recusava
- S6 · 4900 destinos no hook inteiro · espera: dentro de 10 s · obtido: 0,86 s no head; 0,87 s na base
- S7 · heredoc com marcador sem aspas e substituição no corpo · espera: recusa · obtido: recusa

## Rodadas anteriores
### Rodada 2 (E900.1928), head 488c545a7ca646b5aec80d6ced46f240f85d9202: reprovado
Commit do parecer 143f6672fd657054697e16d8e534b1082546a386. CI verde naquele head. A1 e A2 da rodada 1 resolvidos. Afrouxamento real: sim, além do decidido. Registro do CI: 11 de 11 mutantes mortos.

Apontado naquela rodada:

- A3, bloqueante, alto, `hooks/conformidade.py:5341`: uma forma aceita deixava o comando fazer mais do que gravar o modelo; a base recusava.
- A4, bloqueante, alto, `hooks/conformidade.py:3784`: em linha grande, a decisão passava do prazo do hook (11,6 s; 0,72 s na base).
- A5, bloqueante, médio, `hooks/conformidade.py:5347`: uma forma aceita gravava, além do modelo, em arquivo que não é modelo.

### Rodada 1, head 26f3929bdeedb8a0a1f3ca52fa957892f85dccd4: reprovado
Commit do parecer 26f441dda3fbd8f9d05b20b9173b37a153519e09. CI verde naquele head.

- A1, bloqueante: em forma composta, a gravação acabava em parecer de item. Resolvido na rodada 2.
- A2, recomendado: em forma composta, o modelo fora de `templates/projeto` passava. Resolvido na rodada 2.

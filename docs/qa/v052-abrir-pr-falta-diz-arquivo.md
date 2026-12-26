---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-falta-diz-arquivo
commit: 5768fca3eabb837792967d3c959d1103ba634c96
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052 E900.299, a falta por conteúdo fora do UTF-8 diz o nome do arquivo (PR 1789)

Aprovado. A falta passa a nomear o arquivo do diff, com três limites de texto em "Achados".

Afrouxamento real: não. Comparado com a develop, só muda o texto da falta: o caminho do erro continua devolvendo uma falta, o `gh` não é chamado, e `tests/catraca.py` não muda.

- ci: 5768fca3eabb837792967d3c959d1103ba634c96 verde

Lido no `gh pr checks 1789`: suíte, mutação da spec do diff e `catraca` concluídas e verdes; pendente só a bateria que espera o parecer.

## Achados

- A1 (recomendado) bin/forge-abrir-pr:127 · a falta diz o nome, mas não o que fazer (converter o texto para UTF-8, nem como tratar binário); com só o nome fora do UTF-8 e conteúdo legível, sai sem arquivo e sem ação (reproduzido; o segundo caso o PR já declara).
- A2 (recomendado) bin/forge-abrir-pr:116 · o corte em 5 não diz quantos sobraram, ao contrário da falta de conflito: com 5 `.png` antes em ordem e 1 `.md` latin-1, o `.md` não aparece (reproduzido).
- A3 (recomendado) bin/forge-abrir-pr:112 · `tests/*.py` latin-1 na base e já convertido no HEAD sai nomeado sem dizer que a versão ilegível é a da base; quem abre vê o arquivo certo e não sabe o que corrigir (reproduzido).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Falta nomeia o arquivo e não o que se lê | `FaltaForaDoUtf8.test_arquivo_latin1_sai_nomeado_e_o_utf8_nao` | UTF-8 com acento fora da lista | passou |
| Nome passa por `mostrar` | `test_nome_com_caractere_oculto_sai_escapado` | caractere de formato | passou |
| Arquivo apagado, só na base | `test_latin1_apagado_que_so_existe_na_base_tambem_e_nomeado` | merge-base | passou |
| Até 5 arquivos | `test_a_lista_para_em_cinco_arquivos` | 7 arquivos | passou |
| Falta sai mesmo sem arquivo achado | `test_sem_arquivo_achado_a_falta_continua` | lista vazia | passou |

## Cenários e resultado real
Sondas em repositório de brinquedo com `gh` falso. Em todas as linhas com falta, o `gh` não foi chamado.

| Cenário | Saída |
|---|---|
| Só um binário (`.png`) | falta com `img.png`: a catraca também não lê binário, então o nome é da causa |
| Binário e texto latin-1 | os dois nomes |
| 5 binários e 1 texto latin-1 | só os 5 binários (A2) |
| 8 textos latin-1 | os 5 primeiros (A2) |
| Nome com acento (`docs/ação ç.md`) | o nome como é |
| Nome e conteúdo fora do UTF-8 | o nome com o byte escapado, nos dois modos |
| Só o nome fora do UTF-8 | falta sem nome (A1) |
| Latin-1 só na base, `.md` convertido no HEAD | sem falta, PR aberto no `gh` falso |
| Latin-1 só na base, `tests/*.py` convertido no HEAD | falta com o arquivo (A3) |
| Latin-1 fora do diff | falta sem nome, como antes |

## Provas
- `python3 -m unittest tests.test_forge_abrir_pr tests.test_ambiente_git.LeituraEstatica` no head: `Ran 88 tests`, `OK`.
- Vermelho: `bin/forge-testes --vermelho 032904b6bd0737f12b19efc3385f52b2bb3cd9c8 --modulos test_forge_abrir_pr`, saída 0:
  `vermelho: base=032904b6bd07 head=5768fca3eabb módulos=test_forge_abrir_pr (restrito por --modulos)`
  `revertidos à base: bin/forge-abrir-pr, changelog.d/v052-abrir-pr-falta-diz-arquivo.md`
  `mantidos no HEAD: tests/mutantes/v052-abrir-pr-falta-diz-arquivo.json, tests/test_forge_abrir_pr.py`
  `contagem: não prova (passa na base)=72; prova (asserção)=4; prova (exceção)=1`
  Os 4 por asserção são a falta sem o nome. O de exceção (`test_sem_arquivo_achado_a_falta_continua`) cai na base só pela assinatura nova; a prova dele é o mutante da linha 127.
- Mutantes: a rodada local não executou (máquina acima do teto). Vale o check `mutação (specs do diff)` do CI, verde no head.
- Cobertura dos mutantes conferida contra o diff: a procura na base (`bin/forge-abrir-pr:112`), o nome escapado (115), o corte (116) e as duas formas da linha 127 têm mutante declarado em `tests/mutantes/v052-abrir-pr-falta-diz-arquivo.json`. `bin/forge-mutante --conferir`: trechos no lugar.
- Acessibilidade e E2E: não se aplicam (mensagem de linha de comando).

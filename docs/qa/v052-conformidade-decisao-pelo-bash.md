---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-decisao-pelo-bash
commit: ea94383a9ba3fb3a6348557c1b411168029fc21b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, etapa E900.1441 (PR 2044)

Entrega: o hook `conformidade` recusa o Bash que escreve num pedido com a frase da decisão do dono na linha de comando (E900.1416).

- ci: ea94383a9ba3fb3a6348557c1b411168029fc21b verde

Lido pelo `gh pr checks` no head: partes da suíte, instalação, mutação das specs do diff, bateria e catraca concluídas e verdes; pendentes só os status que esperam o parecer.

afrouxamento real: não. A condição nova só acrescenta recusa; o parâmetro novo de `checar_escrita` dispensa apenas essa condição nova, para a gravação feita pelo `forge-check`, e a conferência das linhas protegidas segue antes dela, sem mudança.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Escrita da frase num pedido por `echo`, `printf`, `tee`, `sed -i`, heredoc e `python3 -c` é recusada | CT-01: `test_escrita_com_a_frase_no_pedido_recusa` e sondas S1 a S6 | pedido sem linha protegida, novo e parte arquivada | passou |
| A mesma frase em relatório, corpo de PR ou busca passa | CT-02: `test_ler_anotar_e_gravar_relatorio_seguem_livres` e sondas S7 a S9 | outro arquivo da mesma pasta; gravação pela ferramenta | passou |
| Vale como trava na sessão do Forge | CT-03: `test_na_sessao_do_forge_vale_como_trava` | pedido da pasta de controle | passou |
| O legítimo da develop segue passando | CT-04: sondas comparando o hook da base e o do head | leitura, anotação, commit em branch de trabalho | passou, com as recusas novas da seção abaixo |
| Cada teste novo de regra falha na base e passa no head | CT-05: vermelho antes do verde | n/a | passou para os dois testes de recusa; o de casos livres passa nos dois lados por ser controle |

## Vermelho antes do verde
```
vermelho: base=ae85059e5d84 head=ea94383a9ba3 módulos=test_decisao_pelo_bash (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-decisao-pelo-bash.md, docs/hooks.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v052-conformidade-decisao-pelo-bash.json, tests/test_decisao_pelo_bash.py
tests.test_decisao_pelo_bash.DecisaoPeloBash.test_escrita_com_a_frase_no_pedido_recusa · H=ok · B=falha · prova (asserção)
tests.test_decisao_pelo_bash.DecisaoPeloBash.test_ler_anotar_e_gravar_relatorio_seguem_livres · H=ok · B=ok · não prova (passa na base)
tests.test_decisao_pelo_bash.DecisaoPeloBash.test_na_sessao_do_forge_vale_como_trava · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=2
```
Caso a caso, na base: os 19 casos de recusa do projeto e os 3 da sessão do Forge falham (22 falhas). No head: `tests.test_decisao_pelo_bash` e `tests.test_historico_sem_remover_selo`, 10 testes, OK.

O teste de casos livres é guarda contra recusa a mais; a prova dele são os mutantes das condições que o limitam, em `tests/mutantes/v052-conformidade-decisao-pelo-bash.json`.

## Mutação
- CI: check `mutação (specs do diff) (tests/mutantes/v052-conformidade-decisao-pelo-bash.json)` verde no head. A saída do job não foi lida; vale a conclusão do check.
- `bin/forge-mutante --cobertura --base ae85059e5d84c669901dd5d1289de9eda6cbe410`: rc=0; as três linhas de guarda mudadas em `hooks/conformidade.py` (1951, 2940 e 3548) saem `coberta`.
- Conferido contra o diff: cada operando da condição nova, cada etapa da normalização da frase, a trava na sessão do Forge e o repasse da ferramenta têm mutante.

## Recusas novas que alcançam o trabalho normal
Todas passavam na base e só ocorrem em pedido sem linha protegida ou novo (com linha protegida, a base já recusava a escrita):

- A linha que junta uma escrita no pedido (acrescentar, mover, `git mv`, `git checkout` do arquivo, remover) e um texto ou uma busca com a frase é recusada inteira, mesmo que a frase não vá para o arquivo.
- O programa em `python3 -c` que lê o pedido, cita a frase e grava em outro arquivo é recusado.

Seguiram livres: `grep`, `rg`, `sed -n`, `awk`, laço e `find -exec` de leitura, heredoc de Python só de leitura, `forge-check anotar` (também com redireção e seguido de `git add` e commit), commit com a frase na mensagem em branch de trabalho, corpo de PR e relatório.

É o comportamento que `docs/hooks.md` descreve (a frase na linha de comando) e a saída é rodar a leitura em chamada separada; não abro achado.

## Limite
A leitura é do texto da linha de comando, como `docs/hooks.md` declara; o parecer não afirma que toda forma de escrita é vista.

## Acessibilidade e E2E
n/a: a entrega não tem tela.

## Sondas
- S1 · `echo` da frase com `>>` no pedido sem linha protegida · espera: recusa · obtido: recusa (base: passa)
- S2 · `printf` da frase com `>>` no pedido · espera: recusa · obtido: recusa (base: passa)
- S3 · `tee` no pedido com a frase na linha · espera: recusa · obtido: recusa (base: passa)
- S4 · `sed -i` que põe a frase no pedido · espera: recusa · obtido: recusa (base: passa)
- S5 · heredoc com a frase acrescentado ao pedido · espera: recusa · obtido: recusa (base: passa)
- S6 · `python3 -c` que grava a frase no pedido · espera: recusa · obtido: recusa (base: passa)
- S7 · heredoc de relatório fora de `docs/pedidos/` com a frase e o caminho do pedido · espera: passa · obtido: passa
- S8 · `gh pr edit --body` com a frase e o caminho do pedido · espera: passa · obtido: passa
- S9 · `grep -rn` e `rg` da frase em `docs/pedidos` · espera: passa · obtido: passa

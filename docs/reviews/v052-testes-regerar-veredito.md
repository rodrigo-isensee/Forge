---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-regerar-veredito
commit: 5cfc9d157a8ec79fca9165dd6a62816c3733d794
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, o `--regerar` dá o veredito e a causa certos (E900.1634, PR 2082)

## Rodada 1: achados sobre o d39b926f7
- A1 (bloqueante) bin/forge-testes:1881 · `except Exception` não pega `SystemExit`: gerador único que chama `sys.exit(0)` ao carregar faz o `--regerar` sair 0 sem linha nenhuma (reproduzido; igual na develop). O corpo do PR diz "qualquer exceção". Sugestão: incluir `SystemExit` e um caso no teste.
- A2 (bloqueante) bin/forge-testes:1842 · O `ls-files -v` passa todo nome versionado pelo `decode()` estrito: um nome fora de UTF-8, limpo, dá traceback e saída 1 (reproduzido; 0 na develop). Nenhum nome do repositório é assim hoje. Sugestão: `os.fsdecode` em `git()`, que mantém o 0, com teste.
- A3 (recomendado) bin/forge-testes:1853 · Com `hooks` em link para uma pasta do próprio repositório, o `__pycache__` e o derivado que estejam nela saem 2 com o caminho absoluto (reproduzido; 0 na develop). A ajuda diz que o `__pycache__` fica de fora. Sugestão: o que está na árvore fica só com `fotografia()`.

## Rodada 1: sondas
- S1 · A1: gerador único da cópia só com `import sys` e `sys.exit(0)`; `--regerar --base develop` · espera: rc=2, sem veredito, com a causa · obtido: rc=0, stdout e stderr vazios
- S2 · A2: arquivo `docs/<byte 0xe9>.md` versionado e limpo; `--regerar --base develop` · espera: rc=0, como na develop · obtido: rc=1, traceback de UnicodeDecodeError em `git()`

## Rodada 1: parecer
Reprovado por dois defeitos provados, de correção pequena e no mesmo arquivo. O resto do item está certo.

- **A1** bloqueia porque o item promete o veredito certo quando o gerador não carrega, e aqui sai 0 sem nada ter sido conferido. O defeito já existia na develop; a função é a que este diff conserta.
- **A2** bloqueia porque é regressão deste diff: com o nome versionado e limpo, a develop saía 0. O nome não versionado já dava o mesmo traceback na develop, e a sugestão cobre os dois.
- **A3** não devolve o item: a recusa falha para o lado seguro e diz o caminho.

O parecer de segurança do mesmo head, publicado antes deste, traz os mesmos dois defeitos (A4 e A2 dele) e outros dois de permissão (A1 e A3 dele), que não refiz. A volta é uma só, para todos.

**Os defeitos do pedido reproduzem na develop e somem no head, nos casos que os testes cobrem.** Os testes do head contra o `bin/forge-testes` da base (d7b2e862):

| Defeito | Na base | No head |
|---|---|---|
| Gerador que não carrega (sintaxe, sem `GERADORES`, formato errado; falta o `sys.exit`, A1) | traceback (3 erros) | 2, com a causa |
| Escrita no `config.worktree` (principal e worktree) | 0 | 2 |
| Escrita em arquivo `assume-unchanged` ou `skip-worktree` | 0 | 2 |
| `hooks/` sem permissão de entrar | passa por vazia | `PermissionError`, que vira 2 |
| Nome com quebra de linha ou ESC | cru na mensagem | escapado |
| Mensagem culpa o gerador e manda desfazer | sim | dá as duas causas e manda conferir antes |
| Escrita através da pasta `hooks` em link | 0 | 2 |

A falta de permissão está provada com o erro simulado: o teste roda como root, e não consegui trocar de usuário para prová-la com o modo real.

**`skip-worktree` cabe no item.** É o mesmo ponto cego do `assume-unchanged` (o `git status` cala os dois), sai da mesma condição (`n[0] != "H"`), tem mutante próprio (RV2) e não soma linha de produção. Com `sparse-checkout` ativo, a sonda saiu 0, sem recusa falsa.

**O teste que esperava 0 com `hooks` em link e agora espera 2 está correto.** O git executa os hooks da pasta real, então escrever nela é a escrita que a conferência existe para acusar; o 0 antigo era o defeito REGERAR-HOOKS-POR-LINK. O uso legítimo segue aceito: link sem escrita sai 0, no teste e na sonda com o link para `.githooks`. A recusa indevida que achei é a do A3, rara: `.githooks` só tem dois scripts de shell e nenhum derivado.

**Avisos "valor esperado trocado" (6 testes).** Em cinco, mudou só o começo fixo da mensagem; o código 2, o caminho acusado e a ausência de `regerar rc=` seguem conferidos como antes:
- `test_escrita_em_caminho_ignorado_sai_2_e_o_bytecode_nao`
- `test_escrita_fora_da_lista_fechada_sai_2`
- `test_escrita_no_git_comum_a_partir_de_worktree_sai_2`
- `test_escrita_nos_hooks_ou_no_config_do_git_sai_2`
- `test_lista_fechada_vem_da_copia_da_ferramenta_nao_do_cwd`

No sexto, `test_link_nos_hooks_do_git_nao_e_seguido`, mudou o comportamento esperado, pelo motivo acima; a parte do link dentro de `hooks/` ficou igual.

**A isenção de `not os.path.lexists(caminho)` procede.** A condição saiu do código, e o `except FileNotFoundError` faz o papel dela sem tomar `PermissionError` por ausência. Os dois lados têm mutante morto: RG3 (o ausente é pulado) e RV6 (a falta de permissão não é).

**Mutantes.** No CI do head, as três specs estão verdes: RV1 a RV13, RG1 a RG8 e G10 a G16 morreram. Os seis reancorados (RG1 a RG4, G10 e G16) guardam a mesma condição de antes e morreram sem a marca `(erro)` no log. `--cobertura` e `--conferir` com a base do PR: toda condição mudada coberta ou isenta, e cada trecho no lugar.

**`afrouxamento real:` não.** Nenhuma escrita que a develop recusa passa a ser aceita, e nenhum teste deixa de rodar: a classe `Regerar` roda 30 testes, verdes no head. A catraca ficou verde sem rótulo.

**Tamanho e forma.** 33 linhas somadas e 14 tiradas em `bin/forge-testes`, dentro do teto; fragmento em `changelog.d/` e texto de uso atualizados.

CI da rodada 1: verde no d39b926f79e3b5d9e3aafed18f9c56471a962cfa. O `parecer-seguranca` vermelho naquele head é o status do parecer de segurança, não um job do CI.

# Rodada 2: revalidação do delta (E900.1666)

Delta lido: `d39b926f79e3b5d9e3aafed18f9c56471a962cfa..2b9b7e690f33e8d43df50d8e1b30207391ab1d43` (dois commits, E900.1676; 7 arquivos).

## Rodada 2: achados sobre o 2b9b7e690
- A4 (bloqueante) bin/forge-testes:1825 · A constante nova `SEM_ARQUIVO` repete o nome da que já existe na linha 1049 (texto da nota) e a substitui: o `--afetados` sem teste a rodar sai 1 com TypeError na linha 1060. Regressão deste delta; 5 partes da suíte vermelhas no CI. Sugestão: outro nome para a nova.

## Rodada 2: sondas
- S1 · `bin/forge-testes --afetados --listar -- novo-inexistente.zzz` · espera: rc=0, "nada a rodar" com o motivo · obtido: rc=1, TypeError em `motivo_sem_teste` (linha 1060)
- S2 · A4 numa cópia de rascunho, só com a constante nova renomeada nas linhas 1825 e 1842; os testes vermelhos do CI, o resto de `test_testes_diz_a_causa` e dois da `Regerar` · espera: verdes · obtido: 27 testes, OK
- S3 · A1: gerador com `sys.exit(0)`, `raise SystemExit` e `sys.exit('motivo')` ao carregar; `--regerar --base develop` · espera: rc=2, com a causa · obtido: rc=2 nos três, com o caminho, o tipo e a causa
- S4 · A2: nome com o byte 0xe9 versionado, solto e escondido pelo índice, sem escrita; e com `core.quotePath=false` · espera: rc=0 · obtido: rc=0 nos quatro
- S5 · A2: o gerador escreve no versionado, no escondido pelo índice e num hook com o byte 0xe9 no nome · espera: rc=2, com o nome escapado · obtido: rc=2 nos três, com `\udce9`
- S6 · `sparse-checkout` ativo e derivado marcado `skip-worktree`, sem escrita fora da lista · espera: rc=0 · obtido: rc=0 nos dois
- S7 · o gerador tira o `skip-worktree` de um arquivo sem mudar o conteúdo · espera: rc=2, com o arquivo · obtido: rc=2, com `tests/config.json`

## Rodada 2: parecer
Reprovado por A4. Os dois bloqueantes da rodada 1 estão fechados; o conserto deles trouxe um defeito novo fora do `--regerar`.

**A4, por que bloqueia.** O `--afetados` é o modo que o autor e o envio usam. Quando o diff não tem teste afetado, ele saía 0 com o motivo e agora cai. Quando o mapa pede um módulo sem arquivo, a nota também sai errada: "(2, 20, 40) (fica para o CI)" no lugar de "módulo do mapa sem arquivo". O CI do head está vermelho por isso, e CI vermelho não aprova.

**A4, como fechar.** Dar outro nome à constante nova, por exemplo `ERROS_DE_AUSENCIA`, e reancorar o que cita o nome: RG3, RV6 e RV16, e o motivo da isenta. Teste novo não é preciso, porque os que existem já acusam o defeito. Antes do envio, rode também `tests.test_testes_diz_a_causa` e `tests.test_testes_tocados.ExecucaoAfetados`: a classe `Regerar` sozinha fica verde com o defeito presente.

**A1, fechado.** O `SystemExit`, com qualquer valor, vira saída 2 com o caminho do gerador carregado, a causa e o próximo passo (S3). `KeyboardInterrupt` e `GeneratorExit` seguem com traceback e saída diferente de 0, o que é certo: não passam por veredito. RV24 prova a guarda.

**A2, fechado.** O conserto está em `git()`, por onde passam todos os nomes, e vale para o versionado, o solto, o escondido pelo índice e o hook (S4 e S5). Nos outros usos de `git()` o resultado não piora: o módulo de teste da base com byte inválido segue caindo em `TodosExistiam`, a falha fechada de antes. RV22 e RV23 provam a leitura e a impressão.

**A3** ficou fora por decisão do time e não conta aqui.

**O resto do delta está correto.** `modo_do` decide a ausência num lugar só, e a falta de permissão sai sem veredito. A marca do índice na fotografia devolve o 2 da develop para o arquivo já alterado que é escondido, sem recusa falsa com `sparse-checkout` (S6 e S7).

**Mutantes.** No CI do head, as quatro specs estão verdes: 43 mutantes, todos mortos. Cinco morreram com a marca `(erro)`: RV7, RV8, RV13, RV24 e RG6. Nos que o delta toca é o motivo certo: sem a guarda, a exceção do gerador escapa do `regerar` (RV8 e RV24), ou o `OSError` do gerador ausente muda de tipo (RV7). `--cobertura` e `--conferir` com a Base-sha: toda condição mudada coberta ou isenta, e cada trecho no lugar.

**`afrouxamento real:` não.** Nenhuma escrita antes recusada passa a ser aceita; o delta só acrescenta recusas ao `--regerar`. O A4 é quebra, não afrouxamento: o `--afetados` sai 1, nunca 0 indevido.

**Testes:** classe `Regerar`, 36 testes, OK. Junção com a develop `404b93562` sem conflito. 52 linhas somadas e 16 tiradas em `bin/forge-testes` no PR, dentro do teto.

**CI do head, concluído:** vermelhas as partes 1, 2, 4, 5 e 10 da suíte, e a `bateria`, que as reúne. São 8 testes, todos pelo A4: renomeada a constante, passam (S2). As outras cinco partes, a instalação, a catraca e as quatro specs de mutação estão verdes.

# Rodada 3: revalidação do delta (E900.1666)

Delta lido: `2b9b7e690f33e8d43df50d8e1b30207391ab1d43..5cfc9d157a8ec79fca9165dd6a62816c3733d794` (um commit, E900.1679; 4 arquivos).

## Sondas
- S1 · A4: `bin/forge-testes --afetados --listar -- novo-inexistente.zzz` · espera: rc=0, "nada a rodar" com o motivo · obtido: rc=0, "nada a rodar (nenhum teste afetado)" e "nenhum teste o lê"
- S2 · nomes definidos mais de uma vez no nível do módulo em `bin/forge-testes`, pela árvore sintática, na Base-sha, no 2b9b7e690 e no head · espera: nenhum no head · obtido: nenhum na base, `SEM_ARQUIVO` (1049 e 1825) no 2b9b7e690, nenhum no head

## Parecer
Aprovado. O A4 está fechado e o conserto não trouxe defeito novo; não há achado nesta rodada.

**A4, fechado.** A constante nova se chama `ERROS_DE_AUSENCIA` nos dois lugares que a usam (linhas 1825 e 1842), com o mesmo valor. `SEM_ARQUIVO` voltou a ser só o texto da nota, e o `--afetados` sem teste a rodar sai 0 com o motivo (S1).

**Nenhum outro nome repetido.** O PR acrescenta quatro nomes ao módulo (`ERROS_DE_AUSENCIA`, `errno`, `modo_do` e `visivel`), e nenhum repete outro (S2).

**Mutantes reancorados.** RG3, RV6 e RV16 trocaram só o nome no trecho; a guarda, a mudança e o teste declarado são os mesmos, e o motivo da isenta acompanha. No CI do head, as quatro specs estão verdes, com os 43 mutantes mortos; os que tocam a constante (RG3, RV6, RV16, RV19 e RV20) morreram sem a marca `(erro)`. `--cobertura` e `--conferir` com a Base-sha: toda condição mudada coberta ou isenta, e cada trecho no lugar.

**A1 e A2** seguem fechados: o delta não toca o código deles. **A3** segue como recomendado, fora deste item.

**`afrouxamento real:` não.** O delta só troca um nome; nenhum controle muda de condição, e nenhum teste foi alterado.

**Testes:** `tests.test_testes_diz_a_causa`, `ExecucaoAfetados` e `Regerar`, 85 testes, OK. Junção com a develop `404b93562` sem conflito. O tamanho em `bin/forge-testes` segue o da rodada 2.

- ci: 5cfc9d157a8ec79fca9165dd6a62816c3733d794 verde

As dez partes da suíte, a instalação, a catraca e as quatro specs de mutação estão verdes; pendente só o `bateria (espera parecer)`, que espera os pareceres.

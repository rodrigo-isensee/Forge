---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 91fb3d84ee0e7373cc253e63680f98ad0b0f6adb
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c3 (E1.2742, PR 1586, revalidação)

Delta lido (`forge-check parecer delta`): `c4339081..91fb3d84`; no domínio, `bin/forge-fechar` (`campo_fm`, `fm_do_texto`, `parecer_aprovado_puro`) e `tests/test_fechar_automatico.py`; fora, as duas specs de `tests/mutantes/`. A rodada 1 fica no git.

Afrouxamento real: não. Frente à develop, o `--disparo` só ganha paradas no 3c; sem a opção nada muda.

Gatilhos: controle da fábrica (portão de merge em `bin/forge-fechar`), mescla automática na develop.

Estado da rodada anterior: A1 resolvido (o parecer é escolhido por `branch:` e `pedido:` do frontmatter, o mais novo por data e nome, sem recuo ao nome do pedido; testes nas linhas 346, 351, 359, 364, 371 e 378 do teste). A2 resolvido (`campo_fm` casa `chave: ?` e apara o valor, chave repetida para; teste na linha 383).

## Achados
- A3 (bloqueante) bin/forge-fechar:2641 · o `git grep` recursivo traz candidatos de subpastas (docs/qa/bugs/, docs/security/ameacas/) e `_modelo.md`/README.md, que o forge-check pr não lê (ls-tree sem recursão, pula README e `_`). Arquivo aprovado mais novo ali vence o vigente com aceite e mescla (S1).
- A4 (bloqueante) bin/forge-fechar:2645 · `fm_do_texto` é mais estrito que o forge-check (CR, brancos nas pontas do texto e nas linhas `---`); o candidato que ele não lê é pulado e o aprovado mais antigo vence: falha aberta. O vigente CRLF ou com fecho `--- ` e aceite do dono mescla (S2, S3).

## Sondas
- S1 · harness de tests/test_fechar_automatico.py: docs/qa/x.md com aceite_usuario sim e bugs_medios 1 (data 2026-12-18) e docs/qa/bugs/z.md aprovado puro (data 2026-12-19); rodar --disparo · espera: rc=1 passo 3c, sem merge · obtido: rc=0, 1 merge (`_modelo.md` no lugar de bugs/z.md: rc=0, 1 merge)
- S2 · mesmo harness, docs/qa/x.md aprovado puro e docs/qa/y.md com aceite_usuario sim, bugs_medios 1, data 2026-12-19, gravado com CRLF; rodar --disparo · espera: rc=1 aceite do dono, sem merge · obtido: rc=0, 1 merge; o forge-check lê o y.md (normaliza o CR na leitura da árvore) e o tem como vigente
- S3 · como S2, y.md em LF com a linha de fecho `--- ` (espaço no fim) · espera: rc=1, sem merge · obtido: rc=0, 1 merge; `ler_frontmatter` do forge-check fecha com `strip() == "---"` e lê aceite_usuario=sim

## Detalhe dos achados
**A3.** Evidência: `bin/forge-fechar:2641` (`git grep -l ... -- "docs/$pasta/"`, recursivo, sem filtro de profundidade nem de nome) contra `bin/forge-check:373-379` (`textos_da_arvore`: `ls-tree` da pasta, sem recursão) e `:410` (pula `README.md` e nome com `_`). Caminho: um portão ou autor (engano ou injeção) grava um `.md` com `branch:`, `pedido:`, `parecer: aprovado` e data mais nova numa subpasta da pasta de parecer ou como `_<nome>.md`; o `forge-check pr` do passo 1 nem o vê (nem o confere: autoria, `parecer conferido`, forjado), e o RB5 o escolhe no lugar do vigente `riscos-aceitos` ou com aceite: mescla automática do que o dono mandou ao merge manual (RB5, CA8, CA9). Severidade: média. Correção mínima: o candidato só vale com `rel` igual a `docs/$pasta/<nome>.md` sem `/` no nome, nome diferente de `README.md` e sem `_` no início, o mesmo conjunto de `documentos()`. Teste: S1 com subpasta e com `_modelo.md`, cada um parando; mutante pela guarda. Esforço P. Dono: `devops-engineer`.

**A4.** Evidência: `bin/forge-fechar:2635` (abertura `$0 != "---"`, fecho `$0 == "---"`, texto cru do `git show`) e `:2645` (o candidato sem frontmatter lido segue com `continue`; só o `<nome>.md` sem nenhum outro para) contra `bin/forge-check:396` (texto com CRLF e CR soltos trocados por LF e aparado nas pontas) e `:267` e `:271` (abertura e fecho por `strip() == "---"`). Na rodada 1 o arquivo era um só e a mesma estrição parava (falha fechada); com a escolha entre vários, ela vira pulo. Caminho: o parecer vigente da branch (o mais novo, o que o `forge-check pr` usa) sai com CRLF, com uma linha em branco antes do `---` ou com espaço na linha `---`; o RB5 o pula e lê um aprovado antigo da mesma branch: mescla. Severidade: média. Correção mínima, uma das duas: (a) ler como o forge-check: trocar CRLF e CR por LF, aparar o texto nas pontas e aceitar a abertura e o fecho com brancos (`strip() == "---"`); ou (b) falha fechada: candidato com `$ref` cujo frontmatter não se lê para o 3c, com qualquer nome. Teste: S2 e S3 e a linha em branco antes do `---`, cada um parando; mutante pela guarda. Esforço P. Dono: `devops-engineer`.

Conferido sem achado no delta: `campo_fm` recebe só chaves literais (sem metacaractere de regex no `k`); a ordenação `LC_ALL=C sort` de `data<TAB>caminho` dá a mesma ordem da tupla (data, caminho) do `forge-check pr` (TAB abaixo de todo imprimível, bytes UTF-8 na ordem dos pontos de código; data ausente ou repetida vira vazia, a menor); o grep pelo nome da branch só pré-filtra e quem decide é o frontmatter (teste da linha 351); o escolhido é relido do mesmo `remoto_sha`; a linha SC2015 virou `if ! { ...; }; then continue; fi`, sem mudança de lógica; mutantes novos nas guardas de `branch:` e `pedido:` com a mutação das duas specs verde no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `91fb3d84`: suíte 10/10, mutação das duas specs do diff e da lista, instalação, catraca e bateria verdes; `parecer-review` vermelho e `pareceres` e `bateria (espera parecer)` pendentes, à espera dos pareceres. Rodado localmente: `tests/test_fechar_automatico.py` (59 verdes) e as sondas S1 a S3. Varredura de segredos e de workflow ausentes do PATH (lacuna; o delta não toca workflow nem segredo).

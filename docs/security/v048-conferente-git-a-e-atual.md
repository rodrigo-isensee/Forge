---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-conferente-git-a-e-atual
commit: 16c1f2b21d81f76dfdde78b866a5290caf193a39
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 CONFERENTE-GIT-A-E-ATUAL (E14.119)

1ª rodada completa no head 16c1f2b2 (base 0885e4f8), PR #984 em rascunho. Afrouxa a guarda do papel só de leitura (`R-CONFORMIDADE`) por decisão do dono de 14/11 14:04 (E14.115): `git branch -a` e `git branch --show-current` (este só sozinho).

CI do Revisar-sha: vermelho (run 46197938926: `suíte (python 3.12, parte 1/5)` e `parte 4/5` falham, e com elas o agregado `bateria`). As duas falhas vêm de `agents/conferente.md:21` e são A1 e A2. O código do hook está correto; o parecer reprova só pelo CI vermelho no texto da guarda.

## Gatilhos
Gatilhos: hook de conformidade (guarda do papel só de leitura afrouxada), arquivo protegido `hooks/`, lista de comandos do conferente lida pelo hook.

## Resumo
O afrouxamento no código é exato e não abre escrita. Em `hooks/conformidade.py:1424`, `--show-current` só passa com `args == ["--show-current"]` (igualdade de lista, sem prefixo nem `=`). Em `hooks/conformidade.py:1429`, `-a` entra no mesmo conjunto de `--list` e `-r` por igualdade de palavra, sem marcar `lista`, então `-a <nome>` (padrão sem `--list`) segue recusado em `hooks/conformidade.py:1443`. Toda outra palavra com `-` cai em `hooks/conformidade.py:1438` e é recusada: as agrupadas `-ad`, `-aD`, `-ar`, o `--all`, as abreviações, o `--show-current=x` e as opções de escrita `-D/-d/-m/-M/-c/-C/-f/-u/-t/--track/--unset-upstream/--set-upstream-to/--edit-description/--create-reflog/-l`. O chamador em `hooks/conformidade.py:2887` é o único uso. Ele continua fazendo `return` só depois da gramática. `-c`, `--git-dir`, encadeamento, substituição e redireção continuam barrados antes (`test_qa_encadeamento_e_escape_seguem_recusados`, sem mudança). `git worktree` continua só com `list` exato.

Casos de abuso cobertos por teste: `tests/test_guarda_conferente.py:155` recusa 21 formas de escrita ou de combinação (criar, apagar, renomear, copiar, mover, forçar, agrupadas, `--all`, `--show-current` acompanhado, abreviado ou com `=`, e `git worktree list -a|--show-current`). As leituras aceitas estão em `tests/test_guarda_conferente.py:134`. Os mutantes M1 (prefixo no lugar de igualdade) e M4 (`-a` agrupado) são as duas regressões que abririam escrita, e os dois morrem. Q9 de `versao-033-qa` foi realinhado e continua guardando `-r`.

Superfície fora do afrouxamento, sem mudança: a listagem com `-a` usa o mesmo pager que `git branch` e `-r` já usavam (configuração do repositório; `-c core.pager` continua recusado), e `--show-current` não pagina.

## Achados
- A1 (bloqueante) agents/conferente.md:21 · a seção de comandos permitidos mudou e o hash fixado em tests/test_conferente_estavel.py:15 não foi atualizado: test_secao_identica falha no CI (parte 1/5) e localmente (S1)
- A2 (bloqueante) agents/conferente.md:21 · o texto do conferente passou do teto de instrução (6970 caracteres para um teto de 6936): test_nenhum_agente_passa_do_teto falha no CI (parte 4/5) e localmente (S2); subir o teto é afrouxar

## Sondas
- S1 · python3 -m unittest tests.test_conferente_estavel.ComandosPermitidos.test_secao_identica · espera: OK · obtido: FAIL, 386ada2e… != 03a2e78d… (COMANDOS_SHA)
- S2 · python3 -m unittest tests.test_orcamento_instrucao.Orcamento.test_nenhum_agente_passa_do_teto · espera: OK · obtido: FAIL, conferente: agente_caracteres = 6970 passa do teto 6936

## Detalhe dos achados
**A1.** Evidência: `agents/conferente.md:21` (a linha `git branch` da seção "Comandos permitidos") contra `COMANDOS_SHA` em `tests/test_conferente_estavel.py:15`. Caminho: o hash fixo existe para que nenhuma mudança na lista que o hook lê passe sem ser vista. A mudança aqui é a decidida pelo dono, mas o CI fica vermelho e o PR não pode entrar. Severidade: baixa como segurança, bloqueante como defeito provado (CI). Correção mínima: depois de fechar o texto final de A2, recalcular o hash da seção e atualizar `COMANDOS_SHA` com o comentário citando E14.115 (a decisão de 14/11). Esforço: P. Dono: tech-lead (autor).

**A2.** Evidência: `agents/conferente.md:21` e o teto do orçamento de instrução (6936). Caminho: nenhum, como ataque. É defeito provado no CI. Correção mínima: cortar ao menos 34 caracteres do texto do conferente sem subir o teto. Um caminho é condensar o parêntese do `git branch`, por exemplo "`git branch` (sem argumento, `--list` com padrão, `-r`, `-a`, `--contains <commit>`, combinados; `--show-current` sozinho)", e cortar o resto em outra frase. Esforço: P. Dono: tech-lead (autor).

Sondas sem achado (não provam bloqueante):
- `python3 -m unittest tests.test_guarda_conferente` no head: 28 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-conferente-git-a-e-atual.json`: M1, M2, M3 e M4 morreram. `bin/forge-mutante tests/mutantes/versao-033-qa.json --ids Q9`: Q9 morreu (rev 16c1f2b21d81).
- Gerador combinatório sobre `forma_de_leitura_git("git branch", …)`: todas as sequências de 0 a 3 palavras de um alfabeto de 33 (as 4 leituras, `--contains <commit>`, um nome livre e 25 opções de escrita, agrupadas, longas e abreviadas), ou seja, 37060 combinações. Foram aceitas 140. Nenhuma aceita traz opção de escrita, `--show-current` acompanhado ou nome livre fora de `--list`/`--contains`. O único sinal do gerador foi `--contains x`, em que `x` é o valor do commit e a forma é de leitura.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas da skill ausentes do PATH nesta estação (lacuna registrada, nada instalado): gitleaks, zizmor, actionlint, Semgrep CE. A mudança não toca workflow, dependência nem segredo.

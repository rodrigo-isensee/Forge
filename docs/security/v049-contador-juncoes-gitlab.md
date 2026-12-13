---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contador-juncoes-gitlab
commit: 49e360858f29f23c92af9ceca3c65ec3fcd39c59
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-contador-juncoes-gitlab (E1.1849, PR 1439)

Diff `4a108a57..49e36085`, três commits: o regex `JUNCAO_GITLAB` e a contagem em `entregues` (`bin/forge-contador:19,103`), o mapa em `bin/forge-testes:234`, `tests/test_contador_gitlab.py`, as specs de mutante e o fragmento do changelog. Sem workflow, dependência nem segredo.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 2 · informativa 1. Veredito: reprovado (2 bloqueantes por defeito de comportamento provado, `R-SEGURANCA` "O que bloqueia").

## Gatilhos
Gatilhos: nenhum da lista; portão pedido pelo brief para a contagem que decide o fechamento da versão (20 itens).

## Ataques
- **(1) Sufixo ou nome parecido: fechado.** `'develop-velha'`, `'develop2'`, `'Develop'` e prefixo antes de `Merge` dão `sem contagem`; o `$` exige `'develop'` no fim. Espaço no fim conta 1, mas o próprio git tira o espaço do `%s`: é a junção legítima.
- **(2) Controle ou quebra de linha no assunto: aberto (A1).** `\n` não infla (o `%s` junta as linhas com espaço). `\r`, `\x0b`, `\x0c`, `\x1c`, `\x1e`, `\x85`, U+2028 e U+2029 inflam: uma junção conta 2, porque `splitlines()` (`:102`) parte o assunto nesses separadores. A mesma partição esconde lixo no fim: `Merge branch 'a' into 'develop'` + `\x1c` + `lixo` conta 1. ESC no nome do ramo não chega ao terminal (a saída é só o número).
- **(3) Commit comum com assunto forjado: aberto (A2).** Commit de um pai com o assunto exato `Merge branch 'falso' into 'develop'` conta 1; três desses contam 3. O teste do PR (`tests/test_contador_gitlab.py:67`) só cobre o forjado com texto depois, que o `$` já recusa.
- **ReDoS em `JUNCAO_GITLAB`: fechado.** Âncora no começo (`match`) e um único `.+`: 1 MB sem fecho em 0,001 s, 70 mil repetições de ` into 'develop` em 0,001 s, 1 MB de aspas em 0,005 s, sem match.

## Achados
- A1 (bloqueante) bin/forge-contador:102 · splitlines() parte um assunto em \r, \x0b, \x0c, \x1c-\x1e, \x85, U+2028/2029: uma junção conta 2 e um assunto com lixo após o separador conta 1; defeito provado; explorável: S1, S2; correção: log -z e split no NUL
- A2 (bloqueante) bin/forge-contador:103 · commit de um pai com o assunto exato da junção do GitLab conta como junção (3 forjados contam 3); defeito provado contra o próprio teste (:67); explorável: S3; correção: JUNCAO_GITLAB só com 2 pais (%P)

## Sondas
- S1 · junção --no-ff com -m "Merge branch 'a' into 'develop'" + U+2028 + "Merge branch 'b' into 'develop'" (--cleanup=verbatim), depois forge-contador --raiz · espera: 1.2.1: 1 de 20 · obtido: 1.2.1: 2 de 20 (idem com \r, \x0b, \x0c, \x1c, \x1e, \x85, U+2029)
- S2 · junção --no-ff com -m "Merge branch 'a' into 'develop'" + \x1c + "lixo", depois forge-contador --raiz · espera: 1.2.1: sem contagem de 20 · obtido: 1.2.1: 1 de 20
- S3 · três commits comuns (um pai) com -m "Merge branch 'f<i>' into 'develop'" depois da marca v1.2.0, depois forge-contador --raiz · espera: 1.2.1: sem contagem de 20 · obtido: 1.2.1: 3 de 20

## Detalhe dos achados
- **A1.** Evidência: `bin/forge-contador:102` (`--format=%s` + `.splitlines()`). Caminho de ataque: quem junta à mão na develop (projeto que permite junção local enviada, ou mantenedor) escreve a mensagem da junção com um desses separadores; o contador soma itens que não entraram e adianta o fechamento da versão, ou conta um assunto que não é junção. Nome de ramo não serve de vetor para dois `into 'develop'` (o git recusa espaço no nome do ramo). Severidade: baixa (integridade de uma métrica que decide quando fechar a versão; sem segredo nem fronteira de acesso). Parte já existia para o `PR` (`(#n)` duas vezes); a linha nova a estende ao formato do GitLab. Correção mínima: `git log -z --first-parent --format=%P%x09%s` e `split("\0")` no lugar de `splitlines()`, como `por_dia` já faz (`:115`). Esforço P. Dono: `tech-lead` (autor do E1.1799); teste de abuso com U+2028 e `\x1c`: `qa-engineer`.
- **A2.** Evidência: `bin/forge-contador:103` (`JUNCAO_GITLAB.match(a)` sem olhar os pais). Caminho de ataque: o mesmo ator de A1, com um commit comum, ou um squash cujo título é o da junção sem `(#n)`. Severidade: baixa. Correção mínima: contar `JUNCAO_GITLAB` só quando `%P` tem dois pais ou mais e com `fullmatch`; a junção do GitLab (merge e semi-linear) sempre tem dois pais. Esforço P. Dono: `tech-lead`; teste: `qa-engineer`.
- **Prova da correção.** Apliquei a correção de A1 e A2 numa cópia descartável fora do repositório: os 19 cenários dos ataques dão a contagem esperada (S1 a S3 viram `1` e `sem contagem`) e os 4 testes de `tests/test_contador_gitlab.py` passam sem mudança (OK).
- **Informativo (fora do delta, cartão).** Um commit comum com `Merge pull request #9 from x/y` também conta 1, desde antes deste PR (regex `PR`, `:18`); a mesma exigência de dois pais vale para esse ramo do regex (o `(#n)` do squash tem um pai e fica como está).

## Riscos aceitos e ferramentas
Nenhum risco aceito. PA-7 conferido: AR-4 (o teste limpa `GIT_*` e `PYTHON*` e isola `HOME`), AR-5 (`-I` no teste), AR-12 (`tests/mutantes/v0480-contador-versao-4.json` alinhada à linha nova no 49e36085). Suíte: CI do head verde (suíte 1-10, bateria, catraca, instalação, teto de pulados); pendente só `bateria (espera parecer)`; os pulados são os jobs de push na develop.
- ci: 49e360858f29f23c92af9ceca3c65ec3fcd39c59 verde

Ferramentas: leitura estática do diff, gerador local de cenários (repositórios descartáveis com junções e commits forjados) contra o `forge-contador` do head, cronometragem do regex com entradas de 1 MB. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.

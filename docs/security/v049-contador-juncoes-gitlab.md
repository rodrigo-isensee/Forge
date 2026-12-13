---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contador-juncoes-gitlab
commit: 3dfbf42bc73b2d8513243567f80e67f28cac9db9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-contador-juncoes-gitlab (E1.1873, PR 1439, revalidação)

Volta por delta: `forge-check parecer delta` deu `49e36085..3dfbf42b`; no domínio só `bin/forge-contador` (`:5`, `:102-105`: `log -z --first-parent --format=%P%x09%s`, `split("\0")`, `partition("\t")` e `JUNCAO_GITLAB` só com dois pais ou mais). Fora do domínio, lidos para as sondas: `tests/test_contador_gitlab.py` (3 testes novos S1 a S3, `--cleanup=verbatim` em `juntar`), as duas specs de mutante e o fragmento do changelog. A rodada anterior fica no git (parecer no `d73ae2f7`).

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0 · informativa 1. Veredito: aprovado.

## Gatilhos
Gatilhos: nenhum da lista; portão pedido pelo brief para a contagem que decide o fechamento da versão.

## Ataques
- **(1) S1 e S2 refeitas: fechado.** Junção com dois `into 'develop'` separados por `\r`, `\x0b`, `\x0c`, `\x1c`, `\x1d`, `\x1e`, `\x85`, U+2028 e U+2029 conta 1 (antes 2). Junção + `\r`, `\x1c`, U+2028 ou `\x85` + `lixo` dá `sem contagem` (antes 1): o assunto chega inteiro e o `$` recusa o resto.
- **(2) S3 refeita: fechado.** Três commits de um pai com o assunto exato dão `sem contagem` (antes 3); um pai com U+2028 entre dois assuntos de junção, `sem contagem` (antes 2); uma junção real e dois forjados, 1 (antes 3). Assunto `a b<TAB>Merge branch 'f' into 'develop'` num commit de um pai não engana o campo `%P`: o `partition` corta no primeiro tab, que é o do formato (`%P` não tem tab), e o assunto não casa com o regex.
- **(3) -z com tab e linha vazia: fechado.** Seis itens (junções com corpo depois de linhas vazias, ramo com tab no nome, squashes com tab no assunto e assunto precedido de linhas vazias) contam 6 em 6 commits; junção `'a'\n'b'` conta 1 e junção + `\n` + `lixo`, `sem contagem` (o `%s` junta as linhas e o `$` recusa). Legítimo: junção do GitLab com o corpo `See merge request` conta 1.
- **NUL no objeto commit: fechado.** Commit gravado com `hash-object --literally` e `feat: normal` + NUL + `<sha> <sha>\t<assunto de junção>` na mensagem: o git corta o `%s` no NUL, o log sai com um NUL só e a contagem dá `sem contagem`; o NUL não fabrica commit a mais.

Resultado: 22 de 22 cenários com a contagem esperada no head; os mesmos 22 contra o `bin/forge-contador` do `49e36085` dão 16 falhas (S1 a S3 reproduzem). `tests/test_contador_gitlab.py` no head: 7 testes OK.

## Achados

## Sondas
- S1 · junção --no-ff com -m "Merge branch 'a' into 'develop'" + U+2028 + "Merge branch 'b' into 'develop'" (--cleanup=verbatim; idem \r, \x0b, \x0c, \x1c-\x1e, \x85, U+2029), forge-contador --raiz · espera: 1.2.1: 1 de 20 · obtido: 1.2.1: 1 de 20
- S2 · junção --no-ff com -m "Merge branch 'a' into 'develop'" + \x1c + "lixo" (idem \r, U+2028, \x85), forge-contador --raiz · espera: 1.2.1: sem contagem de 20 · obtido: 1.2.1: sem contagem de 20
- S3 · três commits de um pai com -m "Merge branch 'f<i>' into 'develop'" depois da marca v1.2.0, forge-contador --raiz · espera: 1.2.1: sem contagem de 20 · obtido: 1.2.1: sem contagem de 20

## Detalhe dos achados
- **A1 (bloqueante, rodada anterior): corrigido** em `bin/forge-contador:102-103` (`-z` e `split("\0")`); prova: S1, S2 e `tests/test_contador_gitlab.py` (`test_separador_no_assunto_nao_parte_a_juncao_em_duas`, `test_lixo_depois_do_separador_nao_vira_juncao`).
- **A2 (bloqueante, rodada anterior): corrigido** em `bin/forge-contador:105` (`len(pais.split()) >= 2`); prova: S3 e `test_commit_de_um_pai_com_o_assunto_da_juncao_nao_conta`. A junção octopus (três pais) com o assunto do GitLab conta 1: o git não gera esse assunto em octopus e a contagem não infla além de 1 por commit.
- **Informativo (fora do delta, cartão; sem mudança):** commit de um pai com `Merge pull request #n from x/y` continua contando 1 pelo regex `PR` (`bin/forge-contador:18`), desde antes deste PR. Correção mínima: exigir dois pais também para o ramo `^Merge pull request` do regex (o `(#n)` do squash tem um pai e fica como está). Severidade informativa, esforço P, dono `tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head verde (run 49154740707, suíte 1-10, bateria, catraca, instalação, teto de pulados); pendente só `bateria (espera parecer)`; os pulados são os jobs de push na develop.
- ci: 3dfbf42bc73b2d8513243567f80e67f28cac9db9 verde

Ferramentas: leitura do delta, gerador local de 22 cenários (repositórios descartáveis com junções, commits forjados e objeto commit com NUL) contra o `forge-contador` do head e do `49e36085`. Sem varredura de segredo nem de dependência: o delta não traz segredo, dependência nem workflow.

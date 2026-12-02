---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-integra
commit: 21121a6d1b181b54eee3792a05590f88c0e679db
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (PR 1135, E14.1358, 1ª rodada)

Diff lido: `74aa8118..21121a6d`. Inclui `bin/forge-check` (`juncao_de_item_selado`, a exceção nova em `merges_nao_conferidos` e a chamada em `linhas_de_entrega`), `tests/test_selo_e_entrega.py` (`JuncaoDeItemSelado`), os dois arquivos de mutantes e o fragmento do changelog. Fora do diff, li o caminho que decide o escopo da entrega, que é o que a exceção poderia esconder: `linhas_de_entrega` (`bin/forge-check:3784-3911`), `escopo_pelo_primeiro_pai` (`:3320`), `diferem_dos_dois_pais`, `nomes_do_intervalo` e `briefs_selados`.

## Gatilhos
Gatilhos: controle do Forge (a conferência da entrega passa a aceitar um merge que antes recusava).

## Resumo
- ci: 21121a6d1b181b54eee3792a05590f88c0e679db verde. Em `gh pr checks 1135` estão `pass` as suítes 1/10 a 10/10, a instalação, as baterias (incluindo `bateria (espera parecer)`), as catracas e `teto de pulados`. O `headRefOid` do PR é igual ao Revisar-sha.
- Alcance: a exceção é só um `continue` que tira a recusa "merge não conferido" (`bin/forge-check:2888`). Ela não tira arquivo do escopo. O que o merge traz continua em `arquivos` e passa pela conferência arquivo a arquivo (`:3911`): `confira`, `fora do declarado no brief`, M2 para parecer. Quando a branch também integra a base, `escopo_pelo_primeiro_pai` conta inteiro o merge de outra coisa que não a base (`:3324`). A sonda S1-entrega confirma isso.
- Branch forjada com o nome do item (S1): o assunto é texto livre, então um merge de commit de outra branch com o assunto do `--no-edit` passa na exceção. Não há ganho de ataque: o mesmo conteúdo, num commit direto, já passaria sem exceção, e o arquivo forjado sai como `escopo: confira "bin/estranho"`, à vista de quem confere e no diff do PR. Amarrar o pai a uma ref também não autenticaria nada, porque a ref é do próprio autor. Não abro achado (proporcionalidade).
- Assunto editado: o `fullmatch` sobre `%s` recusa sufixo e prefixo. O `%s` do git junta o primeiro parágrafo numa linha só, e por isso `into\n<branch>` passa (S2). O efeito é o mesmo do `--no-edit`, sem ganho de ataque.
- Merge que traz parecer ou aceite: o aceite é recusado antes da exceção (M9, `:2883`), e a sonda S3 confirma. Parecer em qualquer pasta de `PASTA_E_REGRA` (`:2862`) faz a função devolver False. Isso vale para arquivo trazido, apagado (S6) ou vindo pelo merge invertido (S7), e as sondas S4a (`docs/qa`) e S4b (`docs/devops`) também foram recusadas. O nome vem de `diff --name-only --no-renames merge^1..merge`, então o renome não escapa.
- Branch de outro pedido ou de parecer: só contam os selos do `## Histórico` do próprio pedido, com o sha256 do conteúdo conferido (`briefs_selados`), com `Etapa: codigo` e com `Branch:` diferente da branch do grupo. A sonda S5 confirma que `parecer/*` segue recusada. Sem `caminho` (a chamada antiga), a função fica fechada (`test_sem_o_pedido_reprova_como_antes`).
- Sem linha `parecer conferido`, o comportamento é o de antes: a exceção só roda depois do `if not shas`.
- Testes: rodei `tests.test_selo_e_entrega.JuncaoDeItemSelado` na cópia de revisão (7 OK) e as sondas S1 a S7 num rascunho fora do repositório.

## Detalhe dos achados
Não há achado de segurança. Uma observação de exatidão, que vai ao tech-lead e não é de segurança: a docstring de `juncao_de_item_selado` (`bin/forge-check:2855-2858`) diz que o assunto é o do `git merge --no-edit` e que o assunto editado fecha. Como mostra S2, a quebra de linha no primeiro parágrafo passa. A exceção vale pelo escopo, que continua inteiro, e não pela autenticidade do assunto. Vale dizer isso na docstring para que ninguém a use depois como prova de origem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As ferramentas de varredura de segredos e de SAST não estão no PATH desta estação (lacuna registrada). Fiz revisão manual, rodei os testes novos e as sondas S1 a S7.

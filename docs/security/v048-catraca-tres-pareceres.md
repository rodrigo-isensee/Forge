---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-tres-pareceres
commit: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.747 (E14.727, três pareceres em todo PR para a develop), volta 1 do #1057 no e8ebfbc1

Revalidação por delta do parecer da 1ª rodada (head `0852ebdf`, reprovado pelo A1; o texto fica no git). O `forge-check parecer delta` dá o intervalo `0852ebdf..e8ebfbc1`. No domínio entram `tests/catraca.py`, `tests/test_catraca.py` e `docs/adr/0008-governanca-de-contribuicoes.md`. Fora do domínio, li também os dois arquivos de mutantes. A pergunta era se ainda existe caminho de PR para a develop sem os três pareceres, incluindo a troca de base. Não existe.

Gatilhos: controle do Forge (a catraca, modo pareceres do check exigido `bateria`)

## Achados anteriores
- A1 (bloqueante, 1ª rodada): **resolvido** em `tests/catraca.py:2201`. A regra dos três passa a valer em toda base fora de `BASES_DE_PROMOCAO` (`:2181`, homolog e main), e não só na develop. A base vazia também entra. A sonda S1 virou o teste `test_s1_mesmo_head_sem_parecer_barra_em_toda_base_fora_da_promocao` (`tests/test_catraca.py:2713`), com as bases develop, `melhoria/lixo` e vazia. O mesmo teste confere que o literal é igual às bases de `PROMOCOES`. Apliquei à mão o mutante M9 (`== "develop"`): o teste cai em 2 subtestes, a outra base e a vazia.

## O delta contra os caminhos para a develop
- **PR irmão ou base editada para uma base qualquer:** com base fora da promoção, a catraca exige os três e conta todo arquivo do diff (`:2202-2203`). Um verde de `bateria` no mesmo sha, vindo de outra base, agora também pede os três.
- **Irmão para homolog ou main:** o degrau (`violacoes_do_degrau`, `:2043`) está no job `bateria (passos)`, que o agregador `bateria` exige. Ele barra um head `melhoria/*` nessas bases. A promoção `promocao/X.Y.Z` pede que o sha seja ancestral da develop do servidor (`:2033-2038`), o que um head novo não é. Já `develop` e `homolog` como head só valem com o próprio ramo protegido, e o fork é recusado antes (`:2093`). Na homolog, o QA continua exigido: o filtro agora corta o QA só na main (`:2212`).
- **Dependabot:** a exceção de `_main` vale agora só no modo regras (`:2322`), conforme a decisão "sem exceção". No modo pareceres, o PR do bot cai na regra comum: sem pedido, fica em espera amarela. O mutante M11 e o `Dependabot.test_so_troca_de_sha_passa` prendem isso. A ADR 0008 registra a emenda.
- **Exceção que sobra:** o diff vazio (nada a revisar), como previsto no brief.
- **A2 do review (`: parecer:` mais amplo):** a mudança só tira da lista `outros` o que o `detalhe` já cita. O `riscos-aceitos` sem aceite continua barrando pelo `cmd_pr` (M10, `test_riscos_aceitos_so_passa_com_o_aceite_do_usuario`). Não abre caminho.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei `forge-check parecer delta`, `git diff 0852ebdf..e8ebfbc1` e `python3 -m unittest` nas classes `Pareceres`, `Dependabot` e `ParecerReprovadoBarraSempre` (44 testes, OK). Apliquei o M9 à mão numa cópia e a restaurei. Usei também `gh pr checks 1057`, `gh run view` e a leitura das regras da homolog. O linter e o auditor de workflows não estão no PATH (lacuna); não instalei nada. Não rodei o detector de segredos, porque o delta não traz credencial.
- ci: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd verde

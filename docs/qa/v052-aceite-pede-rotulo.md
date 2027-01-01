---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-aceite-pede-rotulo
commit: b1cc3612dede3752282ed40790353e21e2c6f2db
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052 (PR 2057, aceite de risco pede o rótulo do dono; E900.1513, cobre E900.1383)

## Parecer do head ec215b16d (reprovado, superado pela revalidação abaixo)

Reprovado por dois motivos: o CI do head está vermelho por dois testes reprovados pelo texto novo da regra, e a pasta dos aceites criada como link passa sem rótulo.

afrouxamento real: não. O diff só acrescenta recusas na catraca e um caminho de guarda no `bin/forge-changelog`; nenhum caso que a base recusava passa a ser aceito. O furo do A2 também passa na base.

CI do head (PR 2057): vermelho, concluído. `suíte (python 3.12, parte 7/10)`, `suíte (python 3.12, parte 9/10)` e, por elas, `bateria`. Não é prazo: as anotações dos checks trazem os dois testes reprovados. As demais partes e a mutação passaram; `catraca (espera rótulo)` segue pendente. Nenhuma rodada foi relançada. Por isso não há linha `ci:` de verde.

### Achados do head ec215b16d
- A1 (bloqueante) docs/regras/R-SEGURANCA.md:13 · CI vermelho: a frase nova leva o arquivo a 2033 caracteres (teto 1906) e o núcleo a 37634 (teto 37511). Cabem 3 além da base: mover o texto para fora da regra, sem subir o teto nem cortar regra existente. Dono: tech-lead.
- A2 (bloqueante) tests/catraca.py:1352 · `docs/security/aceites` criada como link para outra pasta passa sem rótulo (rc=0), e `aceite_do_usuario` na árvore aceita o texto; depois, mudá-lo também passa. Recusar o caminho sem barra e os pais como link, também no rótulo preso (l. 1739), com teste e mutante.

### Sondas do head ec215b16d
- S1 · `docs/security/aceites` nasce como link para `docs/qa/aceites-alt`, sem aceite na base · espera: pede o rótulo · obtido: rc=0; leitura do aceite na árvore True, por ref False
- S2 · com o link do S1 já na base, muda só o texto do aceite no destino · espera: pede o rótulo · obtido: rc=0; leitura do aceite na árvore True, por ref False
- S3 · `docs/security` troca para link a outra pasta que tem `aceites/`, sem aceite na base · espera: pede o rótulo · obtido: rc=0

### Critério → teste → resultado no head ec215b16d
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Aceite criado pede rótulo | `test_aceite_novo_sem_rotulo_recusa_e_diz_o_que_e`; sonda | arquivo novo | passou como arquivo; falhou pela pasta em link (A2) |
| Aceite mudado pede rótulo | `test_mudar_ou_apagar_aceite_que_ja_esta_na_base_recusa`; sonda | arquivo na base | passou (S2 é o caso do A2) |
| Aceite renomeado pede rótulo | sondas: dentro da pasta, para fora, para dentro | origem e destino | passou |
| Aceite apagado pede rótulo | o teste de mudar ou apagar; sonda | arquivo na base | passou |
| Aceite trocado por link pede rótulo | sondas: arquivo na base, link novo no arquivo, pasta com aceite na base, pasta sem aceite na base | arquivo e pasta | falhou na pasta sem aceite na base (A2) |
| Parecer comum não pede | `test_parecer_comum_sem_aceite_passa_sem_rotulo`; sondas com nome vizinho e base trazida por merge | prefixo da pasta | passou |
| Rótulo cai se o aceite mudar depois | `test_aceite_trocado_depois_do_rotulo_recusa`; sondas: renomeado, link e segundo aceite | rótulo preso ao conteúdo | passou |
| Rótulo só o do dono | `test_rotulo_de_outra_conta_recusa`, `test_rotulo_retirado_recusa` | conta e retirada | passou |
| Nenhum aceite de verdade muda | `git diff --stat` da base ao head | pasta real | passou: o diff não toca a pasta |

### Execução no head ec215b16d
Sondas em repositórios descartáveis, com eventos e execuções falsos, sobre a catraca daquele head.

- Recusaram (rc=3, espera do rótulo): criado, mudado, renomeado dentro e para fora, movido para dentro, apagado, arquivo trocado por link, link novo no lugar do arquivo, pasta trocada por link com aceite na base; depois do rótulo: renomeado, link e segundo aceite.
- Passaram (rc=0), como esperado: parecer comum, arquivo de nome vizinho, base que traz o aceite por merge, aceite criado depois do rótulo e apagado em seguida (diff líquido sem o arquivo).
- Passaram (rc=0) e não deviam: S1, S2 e S3.

Testes que o diff toca, na cópia daquele head: `python3 -m unittest tests.test_catraca.AceitePedeRotulo tests.test_catraca.Protegidos tests.test_changelog_guarda` deu `Ran 92 tests ... OK`.

Os dois testes do CI, reproduzidos: naquele head, `Ran 2 tests`, `FAILED (failures=2)`; com o `R-SEGURANCA.md` da base, `OK`.

Vermelho antes do verde (`bin/forge-testes --vermelho ef31f9cd9200e13c2fe8a585f51eccd11622bdc5 --modulos test_catraca.AceitePedeRotulo`):

```
vermelho: base=ef31f9cd9200 head=ec215b16d137 módulos=test_catraca.AceitePedeRotulo (restrito por --modulos)
revertidos à base: bin/forge-changelog, changelog.d/v052-aceite-pede-rotulo.md, docs/regras/R-SEGURANCA.md, tests/catraca.py
contagem: não prova (passa na base)=1; prova (asserção)=8
```

O que passa na base é o do parecer comum, provado por mutação à mão em clone descartável: trocando `ACEITES` por `docs/security/` na linha de `regra_protegidos`, o teste falha (`AssertionError: 3 != 0`).

Mutação: os checks `mutação (specs do diff)` de `v052-aceite-pede-rotulo.json` e `est-030-l3.json` passaram no CI daquele head. `bin/forge-mutante --cobertura --base ef31f9cd9200e13c2fe8a585f51eccd11622bdc5` lista a condição mudada como coberta (`tests/catraca.py:1352`).

## Revalidação no head b1cc3612d (delta desde ec215b16d)

Aprovado. Os dois achados estão fechados e não achei defeito novo no delta. O que o merge da develop (69f442b5c) trouxe não é do PR e não foi avaliado.

afrouxamento real: não. Contra a base, o PR só acrescenta recusas: a catraca passa a recusar o aceite de risco e o link (ou arquivo, ou submódulo) no lugar da pasta dele ou de uma pasta acima, o rótulo passa a cair em mais casos, e o `bin/forge-changelog` ganha um caminho de guarda. O `docs/regras/R-SEGURANCA.md` está igual ao da base.

- ci: b1cc3612dede3752282ed40790353e21e2c6f2db verde

`gh pr checks` do PR 2057 neste head, concluído: todos os checks executados passaram, inclusive as 10 partes da suíte, `bateria (pareceres)` e as três specs de mutação do diff; os de push na develop e a cobertura informativa foram pulados. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. O rótulo ainda não foi posto, como previsto. Nenhuma rodada foi relançada.

### Achados do parecer anterior
- A1, fechado: a frase nova saiu; `git diff 69f442b5c b1cc3612d -- docs/regras` sai vazio, e as partes da suíte que caíam passaram.
- A2, fechado: os três caminhos (`docs/security/aceites`, `docs/security`, `docs`) como link novo dão rc=3, inclusive quando o link entra ou troca de destino depois do rótulo.

O terceiro ponto, em `pareceres_do_pedido`, está certo: a pasta dos aceites posta como link não entra mais nos pareceres que podem mudar depois do rótulo.

Limite que sobra, sem achado: com o link já na base, mudar só o texto no destino passa (rc=0). Para o link chegar à base, ele agora pede o rótulo do dono, e a develop não tem link nesse caminho.

## Sondas
- S4 · link novo em `docs/security/aceites`, em `docs/security` e em `docs` · espera: pede o rótulo · obtido: rc=3 nos três
- S5 · link já na base troca de destino; arquivo comum ou submódulo no lugar da pasta · espera: pede o rótulo · obtido: rc=3 nos três
- S6 · com o link já na base, muda só o texto no destino · espera: passa, porque o link só chega à base com o rótulo · obtido: rc=0
- S7 · rótulo por arquivo protegido e, depois, pareceres de review, QA, segurança e registro de bug · espera: passa · obtido: rc=0
- S8 · rótulo no aceite, ou no link, e depois só parecer · espera: passa · obtido: rc=0
- S9 · PR só com pareceres e documento comum; links de nome vizinho (`docs/security/aceites-x`, `doc`) · espera: passa sem rótulo · obtido: rc=0
- S10 · base que traz o aceite por merge; aceite criado depois do rótulo e apagado em seguida · espera: passa · obtido: rc=0

## Critério → teste → resultado no head b1cc3612d
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Aceite criado, mudado ou apagado pede rótulo | `test_aceite_novo_sem_rotulo_recusa_e_diz_o_que_e`, `test_mudar_ou_apagar_aceite_que_ja_esta_na_base_recusa` | arquivo na pasta | passou |
| Link no lugar da pasta ou acima pede rótulo | `test_pasta_dos_aceites_ou_acima_como_link_sem_rotulo_recusa`; sondas S4 e S5 | pasta dos aceites e pais | passou |
| Rótulo cai se o link entrar ou mudar depois | `test_pasta_dos_aceites_que_vira_link_depois_do_rotulo_recusa`, `test_link_da_pasta_dos_aceites_que_troca_de_destino_depois_do_rotulo_recusa` | rótulo preso ao destino | passou |
| Nome vizinho não pede | `test_link_de_nome_vizinho_da_pasta_dos_aceites_passa_sem_rotulo`; sonda S9 | nome inteiro, não o começo | passou |
| PR comum e parecer depois do rótulo não são barrados | `test_parecer_comum_sem_aceite_passa_sem_rotulo`, `test_envio_que_nao_toca_o_aceite_mantem_o_rotulo`; sondas S7 a S10 | falso bloqueio | passou |
| Release com link nesse caminho não sai sem guarda | `test_link_no_lugar_da_pasta_ou_do_arquivo_e_guarda` | pasta e pai | passou |

## Execução no head b1cc3612d
`python3 -m unittest tests.test_catraca.AceitePedeRotulo tests.test_catraca.Protegidos tests.test_changelog_guarda`: `Ran 96 tests in 81.187s`, `OK`.

Vermelho sem o conserto (`bin/forge-testes --vermelho ec215b16d1370aa86f103bd01c1db004a828181e --modulos test_catraca.AceitePedeRotulo`):

```
vermelho: base=ec215b16d137 head=2ec21a8b849f módulos=test_catraca.AceitePedeRotulo (restrito por --modulos)
tests.test_catraca.AceitePedeRotulo.test_link_da_pasta_dos_aceites_que_troca_de_destino_depois_do_rotulo_recusa · H=ok · B=falha · prova (asserção)
tests.test_catraca.AceitePedeRotulo.test_pasta_dos_aceites_ou_acima_como_link_sem_rotulo_recusa · H=ok · B=falha · prova (asserção)
tests.test_catraca.AceitePedeRotulo.test_pasta_dos_aceites_que_vira_link_depois_do_rotulo_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=3
```

Os três casos novos de link falham sem o conserto. O de nome vizinho passa antes e depois, como deve: ele guarda o excesso de recusa. O head impresso é o da cópia, com o commit deste parecer (só `docs/qa/`) sobre o head revisado.

Contra a base do PR (`--vermelho 69f442b5c252b96037343536c156d99c6a88bcfd --modulos test_catraca.AceitePedeRotulo,test_changelog_guarda`): `contagem: não prova (passa na base)=41; prova (asserção)=13`. Entre os 13 estão os dois casos de `test_changelog_guarda` que o PR muda.

Mutação: os checks `mutação (specs do diff)` de `v052-aceite-pede-rotulo.json`, `est-030-l3.json` e `v0481-rotulo-base-alheia.json` passaram no CI deste head; o log do job não foi aberto. `bin/forge-mutante --cobertura --base 69f442b5c252b96037343536c156d99c6a88bcfd` dá como cobertas as quatro linhas de condição mudadas na catraca (linhas 214, 1357, 1735 e 1787).

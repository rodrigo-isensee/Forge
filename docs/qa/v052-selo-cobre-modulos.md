---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-selo-cobre-modulos
commit: 7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052 E900.1434 (PR 2043, selo cobre os módulos)

Veredito vigente: aprovado, na revalidação ao fim deste arquivo. O que vem antes é o registro da 1.ª rodada.

1.ª rodada (head abeb927), reprovada: um mutante declarado sobrevive (CI do head vermelho) e uma linha de guarda nova não tem mutante nem teste. O comportamento pedido funciona no head; o que falta é a prova.

afrouxamento real: nenhum · o selo passa a cobrir o que já cobria mais os módulos, e a falha de leitura deixa de ser exceção (o hook liberaria) e vira selo sorteado (o hook recusa).

## Achados da 1.ª rodada (fechados na revalidação)

- A1 (bloqueante) tests/test_pr_hook_rapido.py:159 · o mutante que tira o nome do selo (bin/forge-check:2312) sobrevive; CI do head vermelho em mutação e bateria. Falta teste que renomeie um módulo, sem mudar o conteúdo, e exija outro selo.
- A2 (bloqueante) bin/forge-check:2304 · o realpath do arquivo principal é guarda sem mutante nem teste: sem ele, o forge-check chamado por link não vê módulo mudado. Falta o teste por link e o mutante.
- A3 (recomendado) bin/forge-check:2310 · os.walk engole o erro de listagem: pasta de módulo que não se lista dá selo estável, contra o texto do docstring e do changelog. Hoje não há módulo em pasta.
- A4 (recomendado) bin/forge-check:2310 · o __pycache__ de um módulo em pasta entra no selo: importar o pacote muda o selo sem mudar fonte, e o resultado gravado deixa de valer. Hoje não há módulo em pasta.
- A5 (recomendado) changelog.d/v052-selo-cobre-modulos.md:2 · gravar a concessão de novo com a mesma mensagem é recusado (já gerou concessão); só resolve com mensagem nova do dono. O texto não diz isso. Comportamento anterior ao diff.

## Sondas da 1.ª rodada

- S1 · renomear um módulo, no head e sem o nome no selo · espera: selo muda nos dois casos de teste · obtido: muda no head; sem o nome não muda e nenhum teste cai
- S2 · forge-check chamado por link, módulo mudado, com e sem realpath · espera: selo muda · obtido: muda no head; sem realpath não muda
- S3 · resultado gravado pelo forge-check da base, lido pelo do head, depois regravado · espera: recusa e depois aceite · obtido: ausente, com o comando forge-check pr a rodar; aprovado após regravar
- S4 · concessão com o gravador antigo, lida e regravada pelo novo · espera: recusa clara e regravar resolve · obtido: adulterada (Gravado-por não é o forge-check carregado); mesma mensagem recusada; mensagem nova fica ativa
- S5 · módulo em pasta importado sem mudar o fonte · espera: mesmo selo · obtido: selo muda pelo __pycache__
- S6 · pasta de módulo com listagem negada (os.scandir simulado) · espera: selo sorteado · obtido: selo se repete

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo mudado, criado, apagado ou trocado por pasta deixa de ser aceito; sem mudança, segue aceito | test_o_hook_so_libera_pelo_resultado_dos_mesmos_modulos; test_a_pasta_entra_inteira_e_pelo_link | módulo a mais e a menos, pasta, link | passou (renomeado: só por sonda, A1) |
| Resultado e concessão antigos recusados com mensagem clara; gravar de novo resolve | sondas S3 e S4 | versão anterior | resultado passou; concessão só com mensagem nova (A5) |
| Cada teste novo falha na develop e passa no head | forge-testes --vermelho | n/a | 4 de 5; o quinto é guarda de não regressão |
| Módulo que não se lê nunca dá selo que vale | test_modulo_ilegivel_nunca_da_um_selo_que_vale | link quebrado | passou para arquivo; pasta não (A3) |

## Cenários e resultado real

### Testes que o diff toca
`python3 -m unittest tests.test_pr_hook_rapido tests.test_autorizacao tests.test_autorizacao_gravar`: 93 testes, OK.

### Vermelho antes do verde
`bin/forge-testes --vermelho ae85059e5d84c669901dd5d1289de9eda6cbe410 --modulos test_pr_hook_rapido,test_autorizacao,test_autorizacao_gravar`, rc=0. Os demais 89 testes passam na base (já existiam ou são de não regressão).

```
vermelho: os cinco da classe SeloCobreOsModulos
test_a_pasta_entra_inteira_e_pelo_link · H=ok · B=falha · prova (asserção)
test_modulo_ilegivel_nunca_da_um_selo_que_vale · H=ok · B=falha · prova (asserção)
test_o_hook_so_libera_pelo_resultado_dos_mesmos_modulos · H=ok · B=falha · prova (asserção)
test_trocar_o_conteudo_de_dois_modulos_muda_o_selo_e_a_ordem_da_pasta_nao · H=ok · B=falha · prova (asserção)
test_outro_arquivo_de_bin_nao_muda_o_selo · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=89; prova (asserção)=4
```

### Mutação
Local: `bin/forge-mutante tests/mutantes/v052-selo-cobre-modulos.json` não rodou em três tentativas (semáforo da máquina acima do teto, CPU estrangulada). `bin/forge-mutante --cobertura --base ae85059e5d84c669901dd5d1289de9eda6cbe410`: rc=0, nada listado.

Do job "mutação (specs do diff)" do CI no head, por linha de guarda (spec sha256 391358d5a77576225b18de63b079c998be879370d039a5ed27d5c42337879fa8):

```
bin/forge-check:2297 morreu (1)
bin/forge-check:2309 morreu (3)
bin/forge-check:2310 morreu (1)
bin/forge-check:2311 morreu (1)
bin/forge-check:2312 sobreviveu (nome do módulo fora do selo); morreram (2)
bin/forge-check:2313 morreu (1, erro)
bin/forge-check:2314 morreu (1)
```

### CI no head
As 10 partes da suíte, instalação e catraca (conferência) verdes. Vermelhos: "mutação (specs do diff)" e "bateria". "catraca (espera rótulo)" pendente pelo rótulo. Sem linha de CI verde por isso.

# Revalidação no head 7ac61f4 (E900.1434)

Aprovado: os cinco achados da 1.ª rodada estão fechados e o delta não trouxe defeito novo. Julgado só o que mudou de abeb927 até 7ac61f4: `bin/forge-check`, `tests/test_pr_hook_rapido.py`, a spec de mutantes, o fragmento do changelog e a ADR 0018.

- ci: 7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73 verde

afrouxamento real: nenhum · frente à develop o selo só passa a cobrir mais (os módulos), e a falha de leitura vira selo sorteado, que o hook recusa. Frente ao head anterior sai do selo só o `__pycache__` de módulo em pasta, que a develop também não cobria; a pasta que não se lista passou a ser recusada.

## Achados fechados
| Achado | Conserto | Prova |
|---|---|---|
| A1 | teste que só renomeia o módulo; a guarda do nome aponta para ele | mutação do CI verde; prova na develop |
| A2 | teste com o `forge-check` chamado por link, com mutante próprio | mutação do CI verde; prova na develop |
| A3 | `os.walk` levanta o erro de listagem, e o selo sai sorteado | falha no head anterior, passa neste |
| A4 | `__pycache__` fora do selo | falha no head anterior, passa neste; sonda S7 |
| A5 | changelog e ADR 0018 dizem que regravar exige mensagem nova do dono | leitura do diff |

## Sondas
- S7 · pacote importado de verdade, com o __pycache__ criado pelo Python · espera: mesmo selo · obtido: mesmo selo
- S8 · fonte mudado e subpasta criada no pacote · espera: selo muda · obtido: muda nos dois
- S9 · link em laço, link quebrado no pacote e módulo que é link quebrado · espera: selo sorteado · obtido: sorteado nos três
- S10 · fonte posto dentro do __pycache__ do pacote e depois mudado · espera: mesmo selo, pasta fora por desenho · obtido: mesmo selo

## Limite do desenho
A sonda S10 é limite do desenho, sem achado: hoje não há módulo em pasta, e o código que importasse de lá está coberto pelo selo.

## Critério → teste → resultado da revalidação
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo mudado, criado, apagado ou trocado por pasta deixa de ser aceito; sem mudança, segue aceito | classe SeloCobreOsModulos | módulo a mais e a menos, nome, pasta, link, `__pycache__` | passou |
| Resultado e concessão antigos recusados com mensagem clara; gravar de novo resolve | sondas S3 e S4 da 1.ª rodada (o selo de módulo em arquivo não mudou no delta) | versão anterior | passou; a concessão exige mensagem nova, agora dito no texto |
| Cada teste novo falha na develop e passa no head | forge-testes --vermelho | n/a | 7 de 9 provam; os 2 restantes são guardas de não regressão (um deles prova contra o head anterior) |
| Módulo ou pasta que não se lê nunca dá selo que vale | test_modulo_ilegivel_nunca_da_um_selo_que_vale; test_pasta_que_nao_se_lista_nunca_da_um_selo_que_vale | link quebrado, listagem negada | passou |

## Execução da revalidação

### Testes que o diff toca
`python3 -m unittest tests.test_pr_hook_rapido tests.test_autorizacao tests.test_autorizacao_gravar`: 97 testes, OK.

### Vermelho antes do verde
Contra a develop (`bin/forge-testes --vermelho ae85059e5d84c669901dd5d1289de9eda6cbe410 --modulos test_pr_hook_rapido`), rc=0. O head 12b4bcd é o 7ac61f4 mais o commit do parecer anterior.

```
vermelho: base=ae85059e5d84 head=12b4bcd93294 módulos=test_pr_hook_rapido (restrito por --modulos)
test_a_pasta_entra_inteira_e_pelo_link · H=ok · B=falha · prova (asserção)
test_chamado_por_link_o_selo_cobre_os_modulos_do_arquivo_real · H=ok · B=falha · prova (asserção)
test_modulo_ilegivel_nunca_da_um_selo_que_vale · H=ok · B=falha · prova (asserção)
test_o_hook_so_libera_pelo_resultado_dos_mesmos_modulos · H=ok · B=falha · prova (asserção)
test_o_pycache_da_pasta_nao_muda_o_selo · H=ok · B=ok · não prova (passa na base)
test_outro_arquivo_de_bin_nao_muda_o_selo · H=ok · B=ok · não prova (passa na base)
test_pasta_que_nao_se_lista_nunca_da_um_selo_que_vale · H=ok · B=falha · prova (asserção)
test_so_renomear_um_modulo_muda_o_selo · H=ok · B=falha · prova (asserção)
test_trocar_o_conteudo_de_dois_modulos_muda_o_selo_e_a_ordem_da_pasta_nao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=17; prova (asserção)=7
```

Contra o head anterior (mesmo comando, base abeb927), rc=0: provam `test_o_pycache_da_pasta_nao_muda_o_selo` e `test_pasta_que_nao_se_lista_nunca_da_um_selo_que_vale` (`contagem: não prova (passa na base)=22; prova (asserção)=2`).

### Mutação
O job "mutação (specs do diff)" do CI concluiu com sucesso no head 7ac61f4 (check-run 164050557411); ele reprova com mutante sobrevivente. A saída por linha não foi lida: o log fica em destino de rede fora do permitido. A rodada local foi recusada por carga (CPU estrangulada no cgroup), sem executar nada.

`bin/forge-mutante --cobertura --base abeb9273992236b72837c28d193d5557583c4763`, rc=0 (resumo, sem os identificadores dos mutantes):

```
spec editada · tests/mutantes/v052-selo-cobre-modulos.json
coberta · bin/forge-check:2305 · declarado, não provado
coberta · bin/forge-check:2308 · declarado, não provado
```

O "não provado" é da própria checagem, que não roda os testes; quem os roda é o job do CI. Conferidas contra o diff, as guardas novas (o erro de listagem, a exceção do módulo que é arquivo e o `__pycache__`) têm mutante.

### CI no head
`gh pr checks 2043`: suíte (10 partes), teto de pulados, instalação, mutação e catraca (conferência) verdes. Pendentes só `bateria (espera parecer)`, `catraca (espera rótulo)` e `pareceres` (falta o de QA).

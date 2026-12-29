---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-pq-literal
commit: 460b5d0fc985f970e200a720b11307dc22c5498f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-29
---
# QA: v052, PR 1975, provas literais no brief (E900.869)

Aprovado. As provas geradas com branch rodam como estão escritas, nenhuma prova saiu do brief e o conteúdo ruim da descrição
continua recusado. Dois achados recomendados, de gravidade baixa.

- ci: 460b5d0fc985f970e200a720b11307dc22c5498f verde

afrouxamento real: não. O `pr-texto` é o mesmo, agora somado ao teto de tamanho; o leitor do log da entrega (`motivo_da_prova`) e o
`.githooks/pre-push` não mudaram; a prova dos afetados passou a testar onde antes saía 0 sem testar. A ressalva é o A1: texto de
instrução, que só pesa se o primeiro passo da receita for pulado. Os arquivos protegidos do diff seguem com a catraca.

## Achados
- A1 (recomendado) bin/forge-check:12334 · a receita em duas chamadas só trunca o log na 1.ª; repetir só a 2.ª no mesmo head herda o `Ran <n> tests` da rodada que falhou, e um rc=0 posterior sem teste é aceito. A receita antiga truncava sempre. Vale também nos dois pronto.md.
- A2 (recomendado) bin/forge-check:12386 · brief sem branch: a linha dos afetados sai com `<branch>` e sem `PREENCHER`; rodada como está dá erro de sintaxe do shell (rc=2, não passa nada em falso). Antes rodava sem branch.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Briefs com branch, de revisão e sem branch gerados em pasta descartável | CT-01 | sem branch | passou, com o A2 |
| Descrição do PR roda como escrita | CT-02 | caminho literal | passou |
| Testes afetados com as refs rodam o `pre-push` inteiro | CT-03 | stdin vazio, branch inexistente | passou |
| A linha das refs não envia nada | CT-04 | remoto local | passou |
| Log do código de saída | CT-05 | comando que falha, sem teste, sem o 1.º passo | passou, com o A1 |
| Descrição ruim recusada pela forma nova | CT-06 | vazio, seção curta, ausente, ilegível | passou |
| Nenhum controle mais fraco | CT-07 | protegidos | passou |

## Cenários e resultado real
Tudo em repositórios descartáveis, com remoto local; nada foi enviado ao origin e nenhum brief foi gravado.

- **CT-01:** `brief gerar` com pedido de prova. Código, revisão e sem branch: rc=0. Etapa `pr`: recusada por falta de pareceres, do
  conferir e do histórico, como se espera de um pedido de prova.
- **CT-02:** `bin/forge-check pronto --so-corpo --corpo <arquivo do corpo do PR 1975>`: rc=0, `só o corpo do PR, falhas: 0`.
- **CT-03:** a linha literal (`git for-each-ref ... | FORGE_PREPUSH_SUITE=afetados .githooks/pre-push`) com o log e o `rc=`:
  checagens baratas ok, trava, plano dirigido, 9 + 31 testes, `rc 0 dirigida 124s`, `rc=0`. O diff dessa rodada foi um commit
  descartável de uma linha em `tests/test_brief_gerar_pq_literal.py`, com a develop do remoto local no head do PR.
  Com o stdin vazio (forma antiga) e com branch inexistente: rc=0 e `nada a enviar`, que o brief novo declara não ser prova.
  **Não rodado:** o `pre-push` com o diff inteiro do PR. O plano local teria 1071 testes e o brief limita a rodada por carga; a
  suíte é a do CI.
- **CT-04:** depois da CT-03, o `git ls-remote` do remoto local continuou com a `develop` no mesmo sha e sem a branch.
- **CT-05:** a receita em duas chamadas, conferida por `motivo_da_prova`: verde aceito; comando que falha, rodada sem teste e log
  sem o 1.º passo recusados. `a; b` com `a` falhando é aceito, como na forma antiga com chaves. O caso do A1 foi aceito.
- **CT-06:** saída da forma antiga (catraca com `PR_BODY`) e da nova, para o mesmo arquivo:

| Corpo | Antiga | Nova |
|---|---|---|
| bom | 0 | 0 |
| vazio, só título, sem a seção de medida, seção curta | 1 | 1 |
| não UTF-8 | 0 | 2 |
| byte nulo | 0 | 1 |
| 200 KB | 126 | 1 |
| arquivo ausente | 1 | 2 |

  Onde o código difere, a forma nova não aprova nada que a antiga recusava. O arquivo ausente ou ilegível sai 2 (não verificável),
  e a prova espera rc=0.
- **CT-07:** leitura do diff: `bin/forge-check`, os dois `pronto.md`, testes, specs e o fragmento. Nenhum hook, workflow, catraca
  ou `tests/config.json` mudou.

## Evidência
- Afetados: `python3 -m unittest` dos quatro módulos do brief: `Ran 108 tests`, `OK`.
- CI do head (run 52589334367): as 10 partes da suíte, `bateria (verificações longas)`, `teto de pulados`, instalação e as duas
  specs de mutação do diff verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. A mutação é a do CI.
- `bin/forge-mutante --cobertura --base b88c0fe3ab3b32668fce1c8354b9e5cf67cea1b9`: rc=0.

```
spec editada · tests/mutantes/v048-brief-d2-corpo-literal.json
coberta · bin/forge-check:1413 · declarado, não provado (provado no CI)
isenta · bin/forge-check:12375(base) · o marcador do corpo entrou no `else` do `if corpo` da mesma função
```

- Vermelho antes do verde (`bin/forge-testes --vermelho`, restrito aos quatro módulos):

```
vermelho: base=b88c0fe3ab3b head=460b5d0fc985 módulos=test_brief_gerar_pq_literal,test_brief_prova_possivel,test_pre_envio_brief,test_conformidade_verde (restrito por --modulos)
ProvasLiterais.test_nenhuma_prova_traz_variavel_nem_crase_e_o_hook_aceita · H=ok · B=falha · prova (asserção)
ProvasLiterais.test_os_afetados_trazem_a_linha_pronta · H=ok · B=erro · prova (exceção)
SoCorpo.test_corpo_que_a_catraca_reprova_sai_1_com_o_motivo · H=ok · B=falha · prova (asserção)
CorpoDoPrNoBrief.test_o_pq_da_catraca_do_brief_passa_e_com_tmpdir_nao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=89; prova (asserção)=15; prova (exceção)=4
```

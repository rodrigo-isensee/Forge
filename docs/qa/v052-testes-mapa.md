---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-mapa
commit: fd6c838c191a48775a1a46ef0bbfe66585552037
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, mapa do forge-testes (E900.812, PR 1963)

Quem muda o `bin/forge-mutante` ou o `bin/forge-changelog` passa a rodar os três módulos que faltavam, com o arquivo alterado, renomeado ou apagado. Com um arquivo mudado, nenhum teste sai do plano. Com dois ou mais, o corte local deixa de rodar alguns módulos que rodava (achado abaixo).

afrouxamento real: nenhum nos controles que barram a junção (suíte, catraca, mutação e pareceres). No corte local (`--afetados` acima do limite), um diff com um dos dois arquivos e mais outro pode trocar módulos antigos pelos novos, porque as vagas são as mesmas; esses módulos ficam para o CI do PR, que roda a suíte inteira.

- ci: fd6c838c191a48775a1a46ef0bbfe66585552037 verde

No `gh pr checks 1963` desse head, só `bateria (espera parecer)` está pendente; os pulados são os de push na develop e a cobertura informativa.

## Achados
- A1 (recomendado) changelog.d/v052-testes-mapa.md:2 · "nada sai do plano" só vale com um arquivo mudado: no corte local de bin/forge-mutante com bin/forge-voltar-versao saem 5 módulos, 2 deles os do próprio voltar-versao; o CI roda todos.

## Por que o achado não bloqueia
O plano de cada arquivo não perde nada, a regra do corte é a da base (cada módulo só enquanto cabe no limite) e o que sai do corte roda no CI, exigido para a junção. O corpo do PR repete a frase.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 os três módulos que leem os dois arquivos entram no plano | CT-01, CT-02 | arquivo alterado, renomeado, apagado | passou |
| CA-2 nenhum teste sai do plano do arquivo mudado | CT-03 | um arquivo | passou |
| CA-2 nenhum teste sai do plano de um diff com dois ou mais arquivos | CT-04 | corte pelo limite | não passou (A1) |
| CA-3 o corte local fica abaixo do limite | CT-03, CT-04 | 1.000 testes | passou |
| CA-4 o que o job de mutação prova | CT-05 | n/a | passou |

## Cenários e resultado real
- CT-01: em cópias descartáveis, cada um dos dois arquivos foi alterado, renomeado e apagado, e `forge-testes --afetados --listar` rodou com a ferramenta da base e a do head. Nos seis casos o head acrescenta os módulos novos (2 no forge-mutante, 1 no forge-changelog), inclusive pelo caminho antigo no renomeado, e nenhum módulo sai.
- CT-02: as mesmas cópias sem `--afetados`. Alterado e apagado dão plano dirigido com os módulos novos; renomeado dá suíte completa, por o caminho novo não ter mapa, na base e no head.
- CT-03: plano dirigido, de afetados e de corte local de cada arquivo, base contra head. Nada sai. Corte local medido aqui: forge-mutante de 581 para 668 testes, forge-changelog de 355 para 360. O corpo do PR diz 546 para 633 e 320 para 325: as diferenças são as mesmas, e não apurei os 35 fixos.
- CT-04: corte local (`corte_local`) de cada um dos dois arquivos junto de cada outro arquivo de `bin/`, `hooks/` e `scripts/`: em 77 de 228 pares algum módulo que entrava na base não entra no head. Dois pares conferidos no comando inteiro (`--afetados --listar`): forge-mutante com forge-voltar-versao perde `test_atualizar_grava_git_neutro`, `test_mutante_controle_nomeia`, `test_prazo_do_git_sem_veredito`, `test_voltar_versao_destino` e `test_voltar_versao_escondido`; forge-changelog com forge-check perde `test_forge_check_volta` (e ganha `test_qa_lote_l10` além do novo).
- CT-05: o job `mutação (specs do diff)` do head terminou em `success` no passo do `forge-mutante`, que roda a spec com `--base` no primeiro pai do merge do PR e propaga o código de saída. Isso prova saída 0: os mutantes no diff morreram e ao menos um teste rodou; a spec não declara equivalente, e os três mutam `bin/forge-testes`, que está no diff. Não prova, sem o registro, a linha de cada mutante nem se a morte foi por asserção ou por erro. O registro do CI não foi lido.
- CT-06: `bin/forge-mutante --cobertura --base 452dacc90991d94bc382e593d6355266ce1d77e5`, rc=0; a lista tem um mutante por nome acrescentado.
- CT-07: `python3 -B -m unittest tests.test_forge_testes_corte_barato`, 17 testes, OK. `tests.test_testes_tocados`, classes `Mapa`, `MapaCobreOQueOsTestesLeem` e `Execucao`, 55 testes, OK.

## Vermelho antes do verde
`bin/forge-testes --vermelho 452dacc90991d94bc382e593d6355266ce1d77e5 --modulos test_forge_testes_corte_barato`, rc=0 (das 17 linhas por teste, as 15 que não são novas saem "não prova (passa na base)"):

```
vermelho: base=452dacc90991 head=fd6c838c191a módulos=test_forge_testes_corte_barato (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-mapa.md
mantidos no HEAD: tests/mutantes/v052-testes-mapa.json, tests/test_forge_testes_corte_barato.py, tests/test_testes_tocados.py
tests.test_forge_testes_corte_barato.MapaLevaQuemLeOArquivo.test_forge_changelog_leva_as_contagens_da_release · H=ok · B=falha · prova (asserção)
tests.test_forge_testes_corte_barato.MapaLevaQuemLeOArquivo.test_forge_mutante_leva_o_prazo_do_diario_e_a_suite_em_partes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=15; prova (asserção)=2
```

Os três testes com lista exata trocada em `tests/test_testes_tocados.py` rodaram numa cópia com o `bin/forge-testes` da base: `Ran 3 tests`, `FAILED (failures=3)`.

## Não verificado
- A suíte inteira e a mutação não foram rodadas à mão: valem as do CI.
- Que não reste outro leitor fora do plano: o corte pedido é de três módulos. `tests/evals/test_erros_por_papel.py` carrega o `bin/forge-mutante` e já não estava no plano dele na base.
- Acessibilidade e E2E: o diff não tem tela.

---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-trava-mascara
commit: 7c6d4794860fd4dc400f9c5a3694f16d336e89b4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052, testes da trava, do locale e da máscara (PR 2073, E900.1600)

## Parecer do head 002720d55 (aprovado, superado pela revalidação abaixo)

Aprovado. O PR só muda testes, fragmento de changelog e a spec de mutantes; nada em `bin/`. Os três achados são recomendados e viram cartão.

`gh pr checks` lido naquele head (`002720d5574abcac478bef870946423c07fe64c3`): tudo concluído e verde, fora `bateria (espera parecer)` e `pareceres`, pendentes pelos pareceres. A suíte não foi rodada de novo à mão.

### Achados do head 002720d55

- A1 (recomendado) tests/apoio_locale.py:24 · a mensagem do locale ausente não diz o que fazer (instalar o en_US.UTF-8); o modo de duas partes liga CI=1 e reprova ali só com "sem prova nesta máquina".
- A2 (recomendado) tests/test_fechar_trava_pr.py:358 · com en_US.UTF-8 no `locale -a` e o `[0-9]` do bash sem casar o U+0663, este teste reprova também fora do CI, onde os outros só avisam (sonda S3, com bash falso).
- A3 (recomendado) tests/apoio_locale.py:21 · a conferência limpa o ambiente (sem LOCPATH); o script sob teste herda. Com LOCPATH sem o locale, os testes de dígito passam sem aviso e sem provar (sonda S4).

### Sondas do head 002720d55

- S1 · locale inexistente, CI ausente ou vazio · espera: avisa e segue · obtido: UserWarning e segue
- S2 · locale inexistente, CI=1 e CI=false · espera: reprova (qualquer valor não vazio) · obtido: reprova nos dois
- S3 · bash falso que sai 1 na conferência, CI vazio, classe LocaleExigido · espera: só aviso fora do CI · obtido: 1 falha em 3 testes (False != True)
- S4 · LOCPATH numa pasta vazia, CI vazio, testes de locale e de dígito · espera: aviso de locale ausente · obtido: 6 verdes sem aviso; o bash com esse LOCPATH não carrega o en_US.UTF-8
- S5 · `[0-9]` com `=~` sobre o U+0663 nesta máquina (bash 5.3) · espera: casa no en_US e no pt_BR, não no C · obtido: como esperado; C.UTF-8 também não casa

### Critério → teste → resultado no head 002720d55

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Locale ausente reprova no CI | `LocaleExigido.test_ausente_no_ci_reprova`, S2 | CI não vazio | passou |
| Fora do CI só avisa e segue | `LocaleExigido.test_ausente_fora_do_ci_avisa_e_segue`, S1 | CI vazio | passou, com a ressalva do A2 |
| Aviso claro para quem não tem o locale | S1, S2 | n/a | claro sobre a causa, sem a ação (A1) |
| Locale presente não é dado como ausente | `LocaleExigido.test_presente_na_maquina_nao_e_dado_como_ausente` | `=~` contra `==` | passou |
| Trava de estado desconhecido para e fica | `TravaPorPr.test_trava_de_estado_desconhecido_para_e_fica` | estado fora de rodando e mesclado | passou |
| Token solto sai mascarado no log | `Fechar.test_l2_mascara_o_token_do_github_solto_de_cada_prefixo` | seis prefixos | passou |
| Testes estáveis | repetição em série, em paralelo e em ordem invertida | ordem, carga | passou |
| Tempo somado cabe no dito | `unittest --durations 0` | 3,7 s declarados | passou: cerca de 1,1 s aqui |

### Cenários e resultado real no head 002720d55

- Oito testes novos ou tocados pelo locale: 8 OK sem CI (1,5 s) e 8 OK com CI=1 em ordem invertida (1,6 s).
- Trava, máscara, locale e dígito na trava: 10 rodadas em série sem falha e 6 em paralelo com rc=0.
- Módulos `test_fechar_trava_pr` e `test_fechar_faixas` inteiros: `Ran 31 tests in 25.896s`, `OK`.
- `test_fechar` inteiro não foi rodado à mão; só o teste novo dele. O módulo vale pelo CI.
- Carga (cgroup `cpu.stat`, sem `cpu.pressure`) no início e no fim das repetições: usage_usec 1045530531315 e 1045716180925; throttled_usec 1300987743324 e 1301009838894.
- Tempo: máscara 0,79 s, trava 0,28 s, os três do locale abaixo de 0,01 s somados. Máquina diferente da do autor; o total fica abaixo do que o corpo do PR diz.
- Acessibilidade e permissões: n/a (sem tela). Rodada como root; o CI roda sem root.

### Vermelho antes do verde no head 002720d55

`bin/forge-testes --vermelho 987e016236f918825bbb89da9148a15437bd3a91 --modulos test_fechar_trava_pr`, rc=0 (trecho, sem a lista por teste):

```
vermelho: base=987e016236f9 head=002720d5574a módulos=test_fechar_trava_pr (restrito por --modulos)
revertidos à base: changelog.d/v052-testes-trava-mascara.md, tests/apoio_locale.py
contagem: não prova (herdada da base)=19; prova (API ausente)=4
```

Os 4 que provam são os 3 de `LocaleExigido` e o da trava de estado desconhecido, todos por falha de carga (a base não tem `exigir_locale`). Como o PR é só de testes e o `bin/` é igual ao da base, a prova de que cada guarda é percebida vem da mutação.

### Mutação e controle no head 002720d55

Valeu o check `mutação (specs do diff)` do CI (job 164389427121), sobre o merge 950442891a3844a4f131bf37e1b60c5f9095fd55: os 11 mutantes de `tests/mutantes/v052-testes-trava-mascara.json` morreram, nenhum com erro. `bin/forge-mutante --cobertura --base 987e016236f918825bbb89da9148a15437bd3a91`, rc=0.

Afrouxamento real: não. Nenhum arquivo de `bin/`, hook, CI ou config mudou, nenhuma asserção saiu e duas entraram.

### Não verificado no head 002720d55

- Máquina real sem o en_US.UTF-8, macOS ou musl: o comportamento foi simulado (S3, S4).
- A exibição do aviso no meio do log da suíte paralela: lida no código, não executada sem o locale.

## Revalidação no head 7c6d47948 (delta desde 002720d55)

Aprovado. Os três achados estão fechados e não achei defeito novo no delta: um commit, só testes, spec de mutantes e fragmento de changelog.

afrouxamento real: não. Nada em `bin/`, hook, CI ou config mudou. Três asserções por prefixo do teste da máscara viraram três sobre a linha inteira, mais estritas: o stderr traz a sequência, o valor não aparece no log e o log traz os seis prefixos mascarados até o fim da linha. Os testes do locale passaram a cobrir mais casos.

- ci: 7c6d4794860fd4dc400f9c5a3694f16d336e89b4 verde

`gh pr checks` do PR 2073 neste head: todos os checks executados passaram, inclusive as 10 partes da suíte, instalação, catraca, `bateria (pareceres)` e a mutação da spec do diff; os de push na develop e a cobertura informativa foram pulados. Pendente só `bateria (espera parecer)`.

### Achados do parecer anterior

- A1, fechado: a mensagem diz o que conferir e como instalar o locale, e que as duas partes do `scripts/suite-partes.py` ligam o `CI` e reprovam (conferido na linha 429 do script). Os dois testes de ausência exigem o trecho do que fazer.
- A2, fechado: o teste de presença compara com o `=~` do bash da máquina, e não com o `locale -a`. Com o bash falso, os 3 testes de `LocaleExigido` passam fora do CI (S6).
- A3, fechado: a conferência leva o LOCPATH. Com ele numa pasta vazia, sai o aviso fora do CI e a reprovação com `CI=1` (S7, S8). LOCPATH vazio não muda o resultado em máquina com o locale (testes verdes sem a variável).

As recomendações dos outros portões que caem nos mesmos testes (contador do git com `exigir_locale`; valor inteiro na máscara) também estão no diff e provadas pelos testes e pela mutação.

## Sondas

- S6 · bash falso que sai 1 na conferência, sem CI, classe LocaleExigido · espera: 3 verdes · obtido: 3 verdes
- S7 · LOCPATH numa pasta vazia, sem CI, LocaleExigido e o teste do contador do git · espera: aviso de locale ausente e segue · obtido: UserWarning no contador, 4 verdes
- S8 · o mesmo LOCPATH, CI=1, teste do contador do git · espera: reprova · obtido: FAIL

## Critério → teste → resultado no head 7c6d47948

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Locale ausente reprova no CI, com o que fazer | `LocaleExigido.test_ausente_no_ci_reprova` | CI não vazio | passou |
| Fora do CI avisa: ausente, sem casar o dígito ou escondido | `LocaleExigido.test_ausente_fora_do_ci_avisa_e_segue`; S7 | locale C e LOCPATH vazio de locales | passou |
| Locale presente não é dado como ausente | `LocaleExigido.test_presente_na_maquina_nao_e_dado_como_ausente`; S6 | veredito do bash da máquina | passou |
| Token solto sai mascarado por inteiro | `Fechar.test_l2_mascara_o_token_do_github_solto_de_cada_prefixo` | maiúscula, sublinhado, dígito, seis prefixos | passou |
| Contador do git não prova calado sem o locale | `Teste.test_contador_herdado_com_digito_de_outra_escrita_para_em_qualquer_locale`; S7, S8 | locale ausente | passou |

## Execução no head 7c6d47948

Classe `LocaleExigido`, o teste da máscara e o do contador do git: `Ran 5 tests in 3.898s`, `OK`. O módulo `test_fechar_trava_pr` inteiro rodou verde no HEAD dentro do vermelho abaixo. `test_fechar` e `test_fechar_git_neutro` inteiros valem pelo CI.

`bin/forge-testes --vermelho 002720d5574abcac478bef870946423c07fe64c3 --modulos test_fechar_trava_pr` (sem as linhas dos testes que passam na base):

```
vermelho: base=002720d5574a head=7c6d4794860f módulos=test_fechar_trava_pr (restrito por --modulos)
revertidos à base: changelog.d/v052-testes-trava-mascara.md, tests/apoio_locale.py
tests.test_fechar_trava_pr.LocaleExigido.test_ausente_fora_do_ci_avisa_e_segue · H=ok · B=falha · prova (asserção)
tests.test_fechar_trava_pr.LocaleExigido.test_ausente_no_ci_reprova · H=ok · B=falha · prova (asserção)
```

O teste da máscara não tem vermelho contra a base, porque `bin/forge-fechar` não muda: a prova dele é a mutação.

Mutação: o check `mutação (specs do diff)` do CI (job 164398283489), sobre o merge do head na develop 144034f4fa9b8b26aace75f09dd2fc049cedae1e, deu os 16 mutantes da spec como `morreu`, nenhum com erro, incluídos os 5 novos. À mão, o `bin/forge-mutante` recusou rodar por CPU acima do teto e nada executou. `bin/forge-mutante --cobertura --base 002720d5574abcac478bef870946423c07fe64c3`, rc=0: nenhuma condição mudada sem mutante.

Carga (cgroup `cpu.stat`): usage_usec 2510833224 antes dos testes e 3466545986 depois das sondas. Não há medida de velocidade neste parecer.

## Não verificado no head 7c6d47948

- O comando de instalação do locale da mensagem não foi executado (pede root e altera a máquina).
- Máquina real sem o en_US.UTF-8, macOS ou musl: simulado (S6 a S8).

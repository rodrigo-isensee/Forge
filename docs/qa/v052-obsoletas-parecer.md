---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-obsoletas-parecer
commit: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v052 E900.17 (PR 1735)

- ci: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4 verde

Aprovado, sem achado novo. Os recomendados dos outros portões já estão guardados e não se repetem aqui.

**Afrouxamento real: não.** Nenhum check, permissão ou exigência de merge muda. Só deixa de ser interrompida uma rodada de testes já em andamento, quando o envio traz apenas pareceres.

## Critério → teste → resultado
Sem especificação com `CA-n`: os critérios vêm do cartão (E900.17) e das perguntas do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só o parecer de devops da branch não cancela | `test_envio_so_do_parecer_de_devops_do_ramo_nao_cancela` e ensaio | ramo sem barra e com duas barras | passou |
| Os quatro pareceres juntos não cancelam | `test_parecer_de_devops_junto_dos_outros_pareceres_nao_cancela` e ensaio | n/a | passou |
| Parecer junto de código cancela | `test_parecer_de_devops_junto_de_codigo_cancela` e ensaio | código antes e depois do parecer na lista | passou |
| Outro documento de devops cancela | `test_outro_documento_de_devops_cancela` e ensaio | nome pelo id, prefixo, sufixo, subpasta | passou |

## Cenários e resultado real

### Ensaio com o script do job
O `run:` foi extraído de `.github/workflows/obsoletas.yml` na base (61f53d3f5) e no commit revisado, e rodado com um `gh` de brinquedo. Todas as execuções saíram com rc=0.

| Envio | Base | Commit revisado |
|---|---|---|
| só o parecer de devops da branch | cancela | segue |
| os quatro pareceres | cancela | segue |
| parecer de devops e código, em qualquer ordem | cancela | cancela |
| outro documento de devops, sozinho ou junto do parecer | cancela | cancela |
| nome pelo id do pedido, prefixo do nome da branch, sufixo `.bak` | cancela | cancela |
| branch sem barra e com duas barras, parecer próprio | cancela | segue |
| lista vazia | cancela | cancela |

Com o `git diff` real dos commits desta branch no lugar da lista:

| Intervalo | Base | Commit revisado |
|---|---|---|
| commit de código (base até ef4a4e88c) | cancela | cancela |
| envio do parecer de devops (ef4a4e88c até 678be8c86) | cancela | segue |
| envio do parecer de segurança (até e5c5db976) | segue | segue |
| envio do parecer de review (até 0c6bf149f) | segue | segue |
| código e pareceres (base até 0c6bf149f) | cancela | cancela |

### Testes do diff
`python3 -m unittest tests.test_obsoletas_parecer tests.test_ci_nao_cancela_parecer`: 11 testes, OK. `forge-check docs --base develop`: ok.

Vermelho antes do verde (`bin/forge-testes --vermelho 61f53d3f5ad8d9269700e706f278f47c0d7059e2 --modulos test_obsoletas_parecer`):

```
vermelho: base=61f53d3f5ad8 head=0c6bf149fb08 módulos=test_obsoletas_parecer (restrito por --modulos)
tests.test_obsoletas_parecer.ParecerDeDevops.test_envio_so_do_parecer_de_devops_do_ramo_nao_cancela · H=ok · B=falha · prova (asserção)
tests.test_obsoletas_parecer.ParecerDeDevops.test_outro_documento_de_devops_cancela · H=ok · B=ok · não prova (passa na base)
tests.test_obsoletas_parecer.ParecerDeDevops.test_parecer_de_devops_junto_de_codigo_cancela · H=ok · B=ok · não prova (passa na base)
tests.test_obsoletas_parecer.ParecerDeDevops.test_parecer_de_devops_junto_dos_outros_pareceres_nao_cancela · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=2
```

Os dois que passam na base guardam o lado que não devia mudar (continuar cancelando).

### Mutantes e suíte
Rodados só no CI, por ordem do brief. No check-run do commit revisado, `mutação (specs do diff) (tests/mutantes/v052-obsoletas-parecer.json)` e as dez partes da suíte estão com `success`. A spec cobre a única linha de guarda mudada, pelos dois lados: tirar a exceção e alargá-la para a pasta toda.

## Não verificado
O cancelamento num envio real ao GitHub enquanto a rodada anterior ainda corre: nesta branch, cada envio de parecer conferido (ef4a4e88c até 0c6bf149f) saiu depois de a rodada de CI anterior terminar.

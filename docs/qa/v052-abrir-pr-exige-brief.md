---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-exige-brief
commit: 04668d84069c3799c21abd5d2d9f14f9a79505d5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: abertura de PR exige o brief selado da branch (PR 1974, E900.864)

- ci: 04668d84069c3799c21abd5d2d9f14f9a79505d5 verde
<!-- gh pr checks 1974 neste head: suíte 3.12 (10 partes), teto de pulados, mutação das duas specs do diff, catraca e instalação em pass; só o marcador "bateria (espera parecer)" pendente -->

## Achados

## Parecer
Aprovado. Sem `--brief`, a branch com brief de código selado é recusada antes das outras conferências, sem chamar o gh; sem brief selado, o PR abre com o aviso.

afrouxamento real: não. A mudança só acrescenta uma recusa e um aviso. As demais conferências e o que barram seguem iguais; `recusar()` imprime o mesmo texto e sai com o mesmo código. Nos dois testes antigos mudados, a comparação continua exata. A catraca do CI está verde.

## Critério, teste e resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: com brief selado, não abre sem citá-lo e diz qual | S2, S2b; `test_abrir_pr_exige_brief` | selo presente | passou |
| CA-2: sem brief, abre | S1; idem | pasta de briefs ausente | passou |
| CA-3: brief de outra branch não conta | S3; idem | nome da branch exato | passou |
| CA-4: brief sem selo não conta | S4; idem | selo ausente | passou |
| CA-5: o que não se lê recusa | S5, S5b, S8; idem | pasta, link quebrado, cabeçalho ilegível | passou |
| CA-6: dois briefs | S6, S6b, S6c; idem | ordem do selo | passou |
| CA-7: as duas listas de avisos só ganharam o aviso novo | diff de `tests/test_forge_abrir_pr.py` | comparação exata da lista | passou |

## Cenários e resultado real
Repositório descartável, origin local e gh falso dos testes. `origin` igual antes e depois; nenhum PR real.

| Sonda | Situação | rc | Chamadas do gh | Saída |
|---|---|---|---|---|
| S1 | sem brief | 0 | 1 | aviso de escopo não conferido e rascunho aberto |
| S2 | brief selado, sem `--brief` | 1 | 0 | `tem brief selado: passe --brief <arquivo>` |
| S2b | o mesmo, com `--brief` | 0 | 1 | rascunho aberto |
| S3 | brief de outra branch | 0 | 1 | aviso e rascunho aberto |
| S4 | brief sem selo | 0 | 1 | aviso e rascunho aberto |
| S5 | pasta no lugar de um `.md` de brief | 1 | 0 | `não consegui saber ...: IsADirectoryError` |
| S5b | link quebrado no lugar de um brief | 1 | 0 | `não consegui saber ...: FileNotFoundError` |
| S5c | bytes sem cabeçalho de brief | 0 | 1 | aviso e rascunho aberto |
| S6 | dois briefs selados, sem `--brief` | 1 | 0 | o do último selo, e o outro citado |
| S6b, S6c | dois briefs, `--brief` com um deles | 0 | 1 | rascunho aberto |
| S7 | brief com CRLF | 1 | 0 | recusa igual à S2 |
| S8 | brief com BOM | 1 | 0 | `não consegui saber ...: o brief não tem Pedido:` |

Leitura dos registros reais da máquina, sem escrever: a branch deste PR acha o brief de código selado dela; uma branch sem brief não acha nada; nenhuma dúvida; menos de 1 s cada.

## Testes e prova
- `python3 -m unittest tests.test_abrir_pr_exige_brief tests.test_forge_abrir_pr`: `Ran 88 tests`, `OK`.
- Vermelho (`bin/forge-testes --vermelho 0b21a2b236be3aa3b1fdab1f4a9a685d1d85ab4e --modulos test_abrir_pr_exige_brief`):

```
vermelho: base=0b21a2b236be head=04668d84069c módulos=test_abrir_pr_exige_brief (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v052-abrir-pr-exige-brief.md
contagem: prova (asserção)=11
```

- Mutação: a do CI, check `mutação (specs do diff)` em pass para `tests/mutantes/v052-abrir-pr-exige-brief.json` e `tests/mutantes/v052-abrir-pr-exige-brief-2.json`, neste head; não rerrodada.
- `bin/forge-mutante --cobertura --base 0b21a2b236be3aa3b1fdab1f4a9a685d1d85ab4e`: toda condição Python mudada listada como coberta.

## Limite observado, anterior a este diff
Com `--brief` apontando para o brief selado de outra branch, o PR abre (sonda: rc=0, 1 chamada do gh). O comando não confere a branch do brief passado, e a descrição do PR já declara isso. A exigência deste item vale para a chamada sem `--brief`.

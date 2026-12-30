---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-contribuicao-env-renomeado
commit: ed5113b48015894ac6b9403b8eab8cae0d9760f1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, etapa E900.1043 (PR 1997)

A conferência da contribuição passa a recusar o arquivo `.env` em qualquer estado do diff menos o apagado, com qualquer caixa e em pasta com qualquer nome. Base `6435b0994cb6b2b3548c2bc5822642bf4af38316`.

afrouxamento real: não. O único caso comparado em que a base recusava e o head passa é o modelo (`.env.example`) em pasta cujo nome o git escrevia entre aspas (aspas, barra invertida, caractere de controle): a base lia o nome citado e recusava por engano um arquivo que o controle manda passar. Nenhum `.env` que a base recusava passa no head.

- ci: ed5113b48015894ac6b9403b8eab8cae0d9760f1 verde

## Critério → teste → resultado
Lado a lado: o script da base e o do head, cada caso num repositório descartável.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `.env` novo, mudado, só o modo, link novo, submódulo | formas do diff, inclusive arquivo vazio e binário | estado no diff | passou: as duas recusam |
| `.env` renomeado, copiado, de tipo trocado | renomeado puro, para nome com sufixo, pasta renomeada, modelo renomeado para `.env`, cópia detectada, arquivo e link trocados | estado no diff | passou: a base passava, o head recusa |
| `.env` apagado ou que deixa de ter o nome | apagado; renomeado para nome comum ou para modelo | estado no diff | passou: as duas passam |
| Caixa | maiúsculas no nome e no sufixo, modelo com o começo em maiúsculas | nome | passou: head recusa |
| Pasta com sinais | aspas, TAB, quebra de linha, CR, ESC, barra invertida, hífen inicial, curingas, acento, byte fora do UTF-8, locale C e UTF-8 | leitura do nome | passou: head recusa; controle sai como `?` |
| Modelos permitidos | `.env.example`, `.env.sample`, `.env.template`, em pasta comum e com sinais | sem recusa indevida | passou |
| Nomes parecidos | sem o ponto inicial, outro separador, prefixo, sufixo sem ponto, pasta chamada `.env` | sem recusa indevida | passou: igual nas duas |
| Contribuição honesta | renomeado, renomeado com mudança, apagado, copiado, link, submódulo novo e mudado, nomes com sinais, diff vazio | sem recusa indevida | passou: mesma saída nas duas |
| Linhas somadas | valor de exemplo com forma de chave em renomeado, com e sem nome `.env` | segunda leitura | passou: o achado por linha se mantém |
| Promoções | `.env` versionado no repositório e na diferença para a `main` | release sem parada nova | passou: nenhum |

## Provas
Vermelho antes do verde (`bin/forge-testes --vermelho 6435b0994cb6b2b3548c2bc5822642bf4af38316 --modulos test_contribuicao_env_renomeado`), saída 0:

```
vermelho: base=6435b0994cb6 head=ed5113b48015 módulos=test_contribuicao_env_renomeado (restrito por --modulos)
revertidos à base: changelog.d/v052-contribuicao-env-renomeado.md, scripts/verificar-contribuicao.sh
mantidos no HEAD: tests/mutantes/v052-contribuicao-env-renomeado.json, tests/test_contribuicao_env_renomeado.py
test_copiado_para_env · H=ok · B=falha · prova (asserção)
test_maiusculas · H=ok · B=falha · prova (asserção)
test_modelo_e_nome_parecido_passam · H=ok · B=falha · prova (asserção)
test_pasta_com_sinais_no_nome · H=ok · B=falha · prova (asserção)
test_renomeado_para_env · H=ok · B=falha · prova (asserção)
test_renomeado_para_env_com_mudanca · H=ok · B=falha · prova (asserção)
test_renomeado_para_modelo_e_env_apagado_passam · H=ok · B=ok · não prova (passa na base)
test_segredo_em_linha_somada_segue_achado · H=ok · B=ok · não prova (passa na base)
test_tipo_trocado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=7
```

No head: `python3 -m unittest tests.test_contribuicao_env_renomeado`, 9 testes, OK.

Mutação: a rodada é a do CI, check `mutação (specs do diff)` em pass no head, com `tests/mutantes/v052-contribuicao-env-renomeado.json`. `bin/forge-mutante --cobertura --base 6435b0994cb6b2b3548c2bc5822642bf4af38316`, saída 0: linhas 33, 34, 36 e 38 de `scripts/verificar-contribuicao.sh` cobertas.

CI do head (`gh pr checks 1997`): suíte, instalação, mutação e catraca em pass; pendente só `bateria (espera parecer)`.

Suíte inteira não rodada à mão. Acessibilidade: n/a.

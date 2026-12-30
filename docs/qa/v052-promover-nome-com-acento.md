---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promover-nome-com-acento
commit: 113d408da4bf213ba2c74af4ee2f36a49eda1bf0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, etapa E900.1013 (PR 1995)

Base `d46c45daec07da909b47ef1f24f0229377bbc6d6`. A promoção passa a conferir o parecer e o fragmento da leva nos nomes testados, nos três modos (completo, `--dry-run` e `--conferir-ref`).

afrouxamento real: não. Em nenhum caso comparado o head passa onde a base parava; o head passa a parar em casos que a base deixava passar, e o arquivo da lista que não se lê agora para também nas pastas de documento livre.

- ci: 113d408da4bf213ba2c74af4ee2f36a49eda1bf0 verde

## Achados

- A1 (recomendado) scripts/promover-homolog.py:238 · o recorte da lista por tipo de mudança é o mesmo da base e não é coberto por este item (médio); vira cartão, detalhe entregue ao coordenador.
- A2 (recomendado) scripts/promover-homolog.py:281 · o remédio citado não junta fragmento de extensão `.MD`: bin/forge-changelog:107 lê só a extensão minúscula (baixo, lido no código).

## Plano e resultado
Repositório, casa, remoto e `gh` descartáveis; base e head lado a lado, cada versão com as próprias ferramentas. Nenhuma promoção real.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer reprovado para, qualquer que seja o nome | lado a lado: acento, espaço, aspas, barra invertida, tabulação, quebra de linha, retorno de carro, separador de linha Unicode, caractere de escape, byte fora do UTF-8, extensão em maiúsculas e mista, curingas, dois-pontos, hífen inicial, emoji, nome comum | nome do arquivo | passou: head para nos três modos; a base deixava passar os nomes com caractere especial e a extensão em maiúsculas |
| Parecer aprovado passa | os mesmos nomes, mais release com versão nova | sem parada indevida | passou |
| Pastas de parecer e documento livre | `docs/reviews`, `docs/security`, `docs/devops` com nome acentuado: reprovado, aprovado, texto livre | pasta livre e pasta estrita | passou |
| Fora da conta continua fora | modelo (início com `_`), subpasta, extensão `.txt` | filtro | passou |
| Arquivo renomeado, modificado e apagado | renomeado sem mudar conteúdo (comum para acento e o inverso), aprovado que vira reprovado, apagado | lista da leva | passou: conta o nome novo; o apagado não conta |
| Parecer que muda de tipo ou não é arquivo comum | link simbólico e submódulo, novos e em troca de tipo | leitura na ref | o head não é mais fraco que a base em nenhum deles; ver A1 |
| Fragmento pendente para a release | release com o fragmento presente, por nome; `README.md`, `Readme.MD`, `.txt`, sem a pasta | versão nova | passou; ver A2 |
| Config da cópia que muda a escrita do nome | `core.quotePath=false`, com acento e com byte fora do UTF-8 | config | passou: a base quebrava com exceção no byte fora do UTF-8; o head para com o nome |
| Leva de nomes comuns | teste do autor e lado a lado | saída e código iguais | passou |

## Provas
`python3 -m unittest -q tests.test_promover_nome_com_acento` no head: 7 testes, OK.

Vermelho antes do verde, `bin/forge-testes --vermelho d46c45daec07da909b47ef1f24f0229377bbc6d6 --modulos test_promover_nome_com_acento`:

```
vermelho: base=d46c45daec07 head=113d408da4bf módulos=test_promover_nome_com_acento (restrito por --modulos)
revertidos à base: changelog.d/v052-promover-nome-com-acento.md, scripts/promover-homolog.py
mantidos no HEAD: tests/mutantes/v052-promover-nome-com-acento.json, tests/test_promover_nome_com_acento.py
contagem: não prova (passa na base)=1; prova (asserção)=6
```

O teste que passa na base é o da leva de nomes comuns, que guarda a igualdade com o comportamento anterior.

Mutação: a spec `tests/mutantes/v052-promover-nome-com-acento.json` rodou no CI do head (check `mutação (specs do diff)`, pass); não rodei à mão, por instrução do brief. `bin/forge-mutante --cobertura --base d46c45daec07da909b47ef1f24f0229377bbc6d6`: rc=0, as linhas de guarda mudadas têm mutante declarado.

CI do head (`gh pr checks 1995`): suíte, instalação, mutação e catraca em pass; pendente só o check que espera o parecer.

Suíte inteira não rodada à mão. Acessibilidade: n/a.

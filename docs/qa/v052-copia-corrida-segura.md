---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-corrida-segura
commit: 0588bceeaf5e0747a3c5608ab7e8533e0c32d567
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: a sobra da instalação só sai de dentro da própria cópia (v052 E900.915)

PR 1980, base `c21712d9345f7c7fbe82cdf48d26b31984b73ab2`. Sem especificação própria: os critérios são os do brief da etapa.

- ci: 0588bceeaf5e0747a3c5608ab7e8533e0c32d567 verde

Lido no `gh pr checks 1980`: os jobs que rodaram passaram, entre eles as 10 partes da suíte, o teto de pulados e a mutação das specs do diff (`tests/mutantes/v052-copia-corrida-segura.json`); pendente só o `bateria (espera parecer)`.

afrouxamento real: não. Nos dois pontos que removem o `<pasta>.novo`, o que o head apaga é subconjunto do que a base apagava: a mesma entrada, e só se a pasta dela ainda está no caminho pedido. Quando não dá para conferir, a sobra fica e a cópia instala a própria.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sobra legítima sai, base e head | CT-01, CT-03 | raiz e subpasta | passou |
| Sobra que é link fica, e o alvo também | CT-02, CT-03 | link para fora da cópia | passou |
| A instalação termina nos dois casos | CT-03 | rc 0 com modelo ou com instalação própria | passou |
| Nomes fora do comum dão o mesmo resultado de antes | CT-04 | espaço, quebra de linha, traço no começo | passou |
| Nada fora da própria cópia é apagado | CT-05 | troca da pasta antes e depois da conferência | passou |
| Nenhum controle fica mais fraco | CT-04, CT-05 e leitura do diff | n/a | passou |

## Cenários e resultado real

Sondas em pasta temporária, com o `bin/forge-copia` da base e o do head lado a lado; cópia do sistema de blocos substituída pela falsa dos testes. Nenhuma limpeza real foi rodada.

- CT-01: sobra legítima, chamada direta: sai nas duas versões; a versionada fica nas duas.
- CT-02: sobra que é link, chamada direta: o link fica e o alvo também, nas duas versões.
- CT-03: `clone --instalar` inteiro, lockfile na raiz e em quatro subpastas, com o destino direto e por um atalho (nome da cópia com espaço e quebra de linha). Sobra legítima: rc 0, sai, a cópia usa o modelo. Sobra link: rc 0, fica, o alvo fica, a cópia instala a própria. 20 casos por versão.
- CT-04: 12 nomes de pasta (entre eles espaço, quebra de linha no meio e no fim, `-`, `--`, `-rf`, pontas com espaço, sufixo ` (deleted)`, caracteres de padrão e byte fora do UTF-8), cada um com sobra legítima, link, versionada e clone que falha. 48 casos por versão.
- CT-03 e CT-04 somados: 68 casos por versão, nenhuma diferença entre base e head.
- CT-05: vermelho antes do verde, só o módulo novo:

```
vermelho: base=c21712d9345f head=0588bceeaf5e módulos=test_forge_copia_sobra (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-corrida-segura.md
contagem: não prova (passa na base)=2; prova (asserção)=6
```

Os 8 passam no head. Os 2 que passam na base guardam o que já valia (sobra legítima e sobra link).

## Mutantes
A rodada é a do CI (job de mutação acima, verde), sem repetir aqui. `bin/forge-mutante --cobertura --base c21712d9`: a condição nova (`bin/forge-copia:632`) está declarada. As linhas de guarda mudadas têm mutante na spec. A abertura sem seguir link (`bin/forge-copia:630`) não precisa de um próprio: sem ela, a conferência do caminho logo abaixo recusa o mesmo caso.

## Limites
- Rodada local como root: recusa por permissão não aparece aqui. Por leitura do código, sem exercer: pasta sem permissão de leitura agora mantém a sobra, o que é mais restrito.
- Sistema sem `/proc` não foi exercido.
- A suíte inteira não foi rodada à mão.

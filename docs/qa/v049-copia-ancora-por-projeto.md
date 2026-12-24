---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-por-projeto
commit: fb780e25da3df8156ad267b2f399776e8d989e63
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049-copia-ancora-por-projeto (PR 1669, E1.3437)

**Aprovado. Afrouxamento real: não.** Nenhuma conferência saiu nem ficou mais fraca: muda o caminho da âncora e nascem os níveis do meio dessa pasta, sem seguir link. A espera automática segue desligada.

- ci: fb780e25da3df8156ad267b2f399776e8d989e63 verde

Check-runs do head lidos pela API: 24 verdes e 5 pulados (4 do push na develop e a cobertura informativa). Não rodei a suíte inteira.

## Achados
- A1 (recomendado) bin/forge-copia:606 · Instalação antiga com modelo e âncora solta: a cópia instala a própria sem erro, mas a chave fica sem espera e sem promoção até remover deps/<chave>. Reproduzido por sonda. É o A1 do review, um cartão só; a PR 3 do desenho resolve.

## Critério → teste → resultado
Não há especificação com `CA-n`; as obrigações são as perguntas do brief e os ataques da linha 1 da §6 do desenho.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cada projeto usa e promove só a sua âncora e o seu modelo | `PorProjeto` (dois clones) e sonda 1 | dois clones do mesmo origin, mesma chave | passou |
| Promover num não muda o outro | sonda 1 | modelo, espera e âncoras do outro, byte a byte, nos dois sentidos | passou |
| `.novo` presa num não barra o outro | `PorProjeto` (`.novo` presa) | resto de promoção interrompida | passou |
| Âncora de um projeto não segura o outro | `PorProjeto` (âncora sem modelo) | âncora sem modelo | passou |
| Modelo vale: a cópia reaproveita | sondas 1 e 2 | âncora restaurada | passou |
| Modelo não vale: instala a própria, sem erro | sondas 1 e 2 | ausente, alheia, link, JSON inválido, pasta, sem modelo, adulterado | passou |
| Instalação anterior ao PR | sonda 3 e `PorProjeto` (âncora solta) | âncora, `.uso` e `.novo` soltas | passou, ver A1 |
| Sem pasta de estado | sonda 4 | prévia não cria; promoção cria os níveis | passou |
| Link e caminho fora do comum | `PorProjeto` e `Promover` | caminho não UTF-8, pasta das cópias como link, `<estado>/deps` ou `<id>` como link, `.claude-plugin/` no projeto | passou |

## Respostas ao brief
- **Dois projetos na mesma máquina:** cada um usa e promove só a sua âncora e o seu modelo. Promover num deles não muda nada no outro. Adulterado o modelo de A, A instala a própria e B segue usando o dele.
- **Reaproveito:** com modelo e âncora íntegros, a cópia usa o modelo. Nos casos inválidos da tabela, sai com código 0, avisa o motivo, instala a própria e não deixa `.novo` na cópia.
- **Instalação de antes:** a âncora antiga é ignorada. Não some, não é lida e não quebra a cópia. O efeito colateral é o A1. A saída manual (apagar `deps/<chave>` da casa) foi conferida: a chave promove de novo. Nesta máquina `~/.local/state/forge/deps` não existe.

## Vermelho antes do verde
`bin/forge-testes --vermelho c304887d06ba6010169b8d7e656938f5633d3d88 --modulos test_forge_copia_deps`, rc=0:

```
contagem: não prova (passa na base)=69; prova (asserção)=19; prova (exceção)=18
```

Os 106 passam no head. A saída que li vinha cortada no começo, por isso rodei à parte os 6 testes de `PorProjeto` contra o `bin/forge-copia` da base, numa cópia em `$TMPDIR`:

```
Ran 6 tests in 8.824s
FAILED (failures=3, errors=3)
```

## Mutação
Não rodei mutantes aqui (restrição de carga do brief). Vale o log do CI, sobre o merge do PR com a develop: as duas specs do diff, todos mortos, nenhum sobrevivente. Guardas pelas linhas de `bin/forge-copia`: 533 (três mutantes), 546, 606, 833, 835 (dois) e 949. Parte deles morre por erro do teste, que passa sem o mutante.

`bin/forge-mutante --cobertura --base c304887d06ba6010169b8d7e656938f5633d3d88`, rc=0: nenhuma condição mudada sem mutante declarado.

## Cenários e resultado real
As sondas são descartáveis: usam o arreio de `tests/test_forge_copia_deps.py`, com projetos em pasta temporária, `cp` falso no lugar do reflink e stack falsa. As 4 passaram. Não viraram teste novo: a obrigação já tem teste no PR.

A `develop` avançou depois da base sem tocar `bin/forge-copia` nem os testes dele, e o merge simulado não tem conflito. Acessibilidade e E2E de tela: não se aplicam.

## Não verificado
- Caminho real da casa igual dentro e fora do sandbox, com promoção e reflink reais. É o critério de reversão do PR, e o desenho o deixa ao `devops-engineer`. Se diferir, a cópia instala a própria.

---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-recusa-legivel
commit: 023a9240d374809ea7484e4a4290291679831aec
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, E900.1594 (PR 2071, a recusa, a coluna, a correção e a trava no fechamento)

- ci: 023a9240d374809ea7484e4a4290291679831aec verde

Estado lido por `gh pr checks 2071` neste head: nenhum check vermelho; pendentes só os que esperam os pareceres. A suíte inteira e a mutação não foram rodadas aqui: valem os checks do CI no mesmo head, com as três specs do diff em pass.

afrouxamento real: não. A relida da trava é uma parada a mais; o recomeço passa a esconder menos texto; as duas variáveis de arquivo deixam de vir do ambiente. A leitura da pasta de `--raiz-pedidos` só decide um aviso, e o veredito segue do `forge-check pr`. Nas specs antigas mudaram os trechos, com as mesmas guardas.

## Achados

- A1 (recomendado) bin/forge-fechar:1648 · coluna comum muda na tela: em LANG=C ou POSIX, nome com acento ou o traço longo sai como `$'...'` em octal; vírgula, & e apóstrofo ganham barra invertida em qualquer locale. Só a impressão; o movimento recebe o nome cru. Severidade baixa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A recusa no recomeço diz a causa | `RecusaNoRecomeco` (4 testes) | byte nulo, byte inválido, texto igual ao aviso sem ser aviso, variável do ambiente | passou |
| Coluna sai escapada no ensaio e no movimento | `ColunaImpressa` (3 testes) | caractere de controle, substituição de comando | passou |
| Coluna de nome comum segue igual | `test_coluna_comum_sai_como_sempre`, sondas S1 a S3 | acento, pontuação, locale | passou em UTF-8 sem pontuação; ressalva no achado |
| Correção lida na pasta de `--raiz-pedidos` | `CorrecaoNaRaizPedida` (2 testes) | pasta com espaço, situação oposta na pasta de controle | passou |
| Trava trocada ou apagada para com código 1 | `TravaAntesDaJuncao` (4 testes) | recomeço, PR já juntado por outra sessão | passou |
| A parada não deixa trava presa | sondas S4 e S5 | rodada seguinte | passou |
| Fechamento simples, recomeço, lote e ensaio seguem iguais | suíte do CI neste head | n/a | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 987e016236f918825bbb89da9148a15437bd3a91 --modulos test_fechar_recusa_legivel`, saída 0:

```
vermelho: base=987e016236f9 head=023a9240d374 módulos=test_fechar_recusa_legivel (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-recusa-legivel.md
contagem: não prova (passa na base)=4; prova (asserção)=10
```

Os 14 passam no head. Os 4 que passam na base guardam o que não podia mudar: a coluna comum, o texto real do aviso, o recomeço normal e o PR já juntado.

## Mutantes
`bin/forge-mutante --cobertura --base 987e016236f918825bbb89da9148a15437bd3a91`, saída 0: toda condição Python mudada tem mutante. As duas linhas "texto sem mutante" são a declaração inicial de `trava_lida` e o desempacotamento dos argumentos do leitor, sem condição. A rodada de mutantes é a do CI.

## Método das sondas
Pelas classes de teste do projeto, em repositório descartável delas; S2 pela função `coluna_impressa` extraída do script.

## Sondas

- S1 · ensaio, LANG=C, coluna `Em revisão` · espera: o nome como no quadro · obtido: `$'Em revis\303\243o'`
- S2 · coluna `Teste & Homologação`, en_US.UTF-8 · espera: o nome como no quadro · obtido: `Teste \& Homologação`
- S3 · ensaio, en_US.UTF-8, coluna `Em revisão` · espera: nome sem mudança · obtido: sem mudança
- S4 · trava apagada antes da junção, no recomeço, e nova rodada · espera: código 1, sem junção, e a seguinte fecha · obtido: código 1, sem junção, sem trava; a seguinte saiu com 0
- S5 · trava trocada por a de sessão morta, e nova rodada · espera: código 1 e a seguinte libera a morta · obtido: código 1; a seguinte liberou a trava e saiu com 0

## Não verificado
- Três sessões de verdade no mesmo PR: a troca da trava é simulada no último passo antes da junção. A janela entre a relida e a junção segue, como o PR declara.
- Execução como usuário sem root: fica para o CI.

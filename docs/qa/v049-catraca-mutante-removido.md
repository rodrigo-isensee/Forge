---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-mutante-removido
commit: c5f08ffb70d9d69d742ed74e53ee455ca397ca8a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: catraca acusa o mutante retirado (v049, E1.4253, PR 1897)

- ci: c5f08ffb70d9d69d742ed74e53ee455ca397ca8a verde
`gh pr checks 1897`: todos concluídos e verdes; pendente só `bateria (espera parecer)`. Suíte (10 partes) e mutação são as do CI.

afrouxamento real: não. A regra nova só acrescenta recusa. Na leitura das specs, a ausente continua pulada e a vazia no head passa a sair como inválida (aperta). A única violação que o rótulo libera no CI é `R-CONFORMIDADE` por mudança em `tests/catraca.py`, caminho protegido.

## Achados
- A1 (recomendado) tests/catraca.py:1234 · guarda que vai intacta para outro arquivo (renomeado ou módulo dividido) perde o mutante sem acusação: o trecho só é procurado no arquivo antigo. Reproduzido com `git mv` e o mutante apagado.
- A2 (recomendado) tests/catraca.py:1201 · um mutante largo, que troca duas guardas de uma vez, cobre os dois mutantes retirados: passa, e a prova de cada guarda em separado some. Reproduzido; fica visível só no diff da spec.

## Critério → teste → resultado
Critérios tirados do brief e do cartão (não há `CA-n`). CT-01 a CT-10 são repositórios pequenos meus, com base e head, na pasta temporária da etapa; MR é a classe `tests.test_catraca.MutanteRemovido`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| mutante apagado com a guarda viva barra | CT-01; MR | um mutante de três | passou (barra) |
| spec apagada barra | CT-02; MR | todos os mutantes da spec | passou (barra os três) |
| trecho que saiu passa | CT-03; MR | linha removida | passou |
| mutante movido de spec passa | CT-04; MR | spec nova no diff | passou |
| id renomeado passa | CT-05; MR | mesmo trecho | passou |
| realinhamento passa | CT-06; MR | mais contexto, mesmo ponto | passou |
| guarda reindentada com o trecho ainda contido barra | CT-10 | trecho como subtexto da linha | passou (barra) |
| arquivo da guarda renomeado | CT-07 | outro caminho | passa sem acusar (A1) |
| mutante largo no lugar de dois | CT-08 | faixa que contém as outras | passa sem acusar (A2) |
| mesmo trecho com troca inócua | CT-09 | troca que não muda o comportamento | passa na regra; a spec está no diff e a mutação do CI a roda |
| a mensagem diz qual sumiu e o que fazer | CT-01, CT-02 | vários mutantes | passou |

## Mensagem observada
```
R-QA: mutante retirado com o trecho ainda no código: tests/mutantes/p.json <id> (exemplos/x.sh). Por quê: (...). Corrigir: devolva o mutante ou declare outro no mesmo ponto do arquivo, ou declare `R-QA` no `[afrouxa-regra: ...]` do título e peça o rótulo ao dono (docs/regras/R-QA.md)
```
Traz a spec, o mutante, o arquivo e a saída. Acima de cinco, mostra os cinco primeiros e a contagem do resto (MR).

## Cenários e resultado real
- Os dois achados são limites do desenho: o primeiro segue o "trecho no arquivo do head" declarado no PR, e o segundo não está nos limites que o PR lista. Teste de negócio (`R-DECISAO`): não nos dois, são só da catraca.
- MR no head: `Ran 22 tests in 17.723s`, `OK`.
- Specs do repositório contra o validador atual, para a recusa de spec ilegível na base não barrar mudança legítima: `specs 2291 invalidas 0`.
- Carga no cgroup (`cpu.stat`) na rodada da classe, 17:09:50 a 17:10:09: usage_usec 59423041609 para 59497699044; nr_throttled 148108 para 148295; throttled_usec 123115887073 para 123214308110. Máquina com limitação de CPU; não há medida de velocidade neste parecer.

### Vermelho antes do verde
`forge-testes --vermelho 28756934c2ee1297a40d05eae43ea6ee6d75dcc9 --modulos test_catraca.MutanteRemovido`
```
vermelho: base=28756934c2ee head=c5f08ffb70d9 módulos=test_catraca.MutanteRemovido (restrito por --modulos)
revertidos à base: changelog.d/v049-catraca-mutante-removido.md, tests/catraca.py
contagem: não prova (passa na base)=7; prova (API ausente)=1; prova (asserção)=14
```
Os 7 que passam na base são os casos de "passa"; todos ficam verdes no head.

### Mutação
`bin/forge-mutante --cobertura --base 28756934c2ee1297a40d05eae43ea6ee6d75dcc9`: todas as linhas listadas saíram `coberta`, rc=0.

Rodada: a do CI (jobs `mutação (specs do diff)`, specs `tests/mutantes/v049-catraca-mutante-removido.json` e `-2.json`, rev=38ecb9e1807ccf2d612b3bd56fbc765b5af2c84b, o merge do PR): os 19 mutantes declarados saíram `morreu`, sem sobrevivente e sem rodada sem veredito. Três deles morrem por erro do teste declarado, com o controle verde.

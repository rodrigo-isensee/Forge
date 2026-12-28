---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promocao-prova-da-rodada
commit: 7171db7a7449c3f9d126f608a0cc570c060d0b66
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, PR 1889 (P6 só conta o check da rodada do PR de promoção), E1.4198

## Achados
- A1 (recomendado) bin/forge-fechar:2145 · com o PR de promoção fechado sem merge no sha da marca, o P5 só olha os abertos e abre outro; o P6 então sempre para, e reabrir o 1.º e fechar o 2.º também para (sonda). Sugestão: o P5 parar antes de criar e mandar reabrir o fechado do mesmo sha.

## Parecer
Aprovado. Instância diferente da autora; diff `7b55ce44..7171db7a`: 1 commit, 6 arquivos, `bin/forge-fechar` com +7/-2, um comportamento só.

O que o brief pediu para conferir:
- **Dados do PR certo.** O P6 define `ref="$ramo"` e `remoto_sha="$sha"` antes da chamada; `alvo=homolog` vem do início de `promover_marca`, e `pr_n` vem do P5, do PR aberto com base `homolog` e head da marca ou do recém-criado. São as quatro variáveis que o filtro usa. O ramo `promocao/<versão>` entra codificado (`promocao%2F...`) na comparação do ramo da rodada, e com a barra na lista de PRs.
- **Dados reais (só leitura).** No PR 1839, a última promoção, `bateria`, `bateria (python 3.14)` e `catraca` em `success` são de suítes `pull_request` do ramo `promocao/0.50.9`; na suíte do push, o único dos três nomes é a `bateria (python 3.14)` em `skipped`, que não conta. Os exigidos do ruleset da `homolog` são esses três. O campo `pull_requests` vem preenchido com o PR aberto: visto no PR 1889, não num PR de promoção aberto.
- **Releitura depois da espera.** `estado_do_pr` esvazia as variáveis antes de ler; base trocada, head trocado ou leitura que falha caem no `die`, antes de `mesclar_direto`. Os três casos têm teste, que confere também que não houve merge.
- **`p3_cancelado`.** O bloco que tira a execução superada não mudou e roda antes do filtro da prova; o verde de fora do PR pode superar um cancelado, mas não conta como exigido. O teste cobre os dois lados.
- **`gh` falso.** Não solta outro teste: ramo `promocao/` passou a exigir a base `homolog` (antes aceitava só `develop`), e os demais seguem exigindo `develop`.

**Consequência declarada (2.º PR do mesmo ramo e commit): aceitável, com o A1.** A parada é para o lado seguro e tem a razão do passo 6: a rodada lista todo PR aberto do head e não diz qual a disparou. Mas aqui ela pesa mais que no passo 6. Lá, um commit novo resolve; aqui o head é a marca, que não muda. E quem abre o 2.º PR é o próprio script. Sonda com o ambiente de teste do módulo:
- 1.º fechado, comando repetido: o P5 abre o 2.º e o P6 para (rc 1);
- 1.º reaberto e 2.º fechado: para também (rc 1);
- 1.º reaberto antes de existir o 2.º: promove (rc 0).

Logo, a orientação do PR ("reabrir, e não abrir outro") só vale antes de repetir o comando; depois, o script não promove mais essa marca. Não bloqueia: nada é mesclado sem prova, e nos 3 PRs `promocao/*` fechados sem merge que li (609, 1453 e 1671) nenhum outro PR da lista para a `homolog` tem o mesmo sha.

Resíduo, sem achado: a releitura não confere o estado nem se o nome do ramo ainda resolve para `pr_n`. PR fechado faz o merge falhar e o script parar; um PR novo do mesmo ramo só passaria se nascesse entre a última lista de PRs e o merge, janela da ordem da que o PR declara.

afrouxamento real: não. O P6 passa a exigir mais (prova da rodada e releitura do PR) e nenhuma parada saiu. O mutante de `tests/mutantes/v0478-fechar-checks.json` que tira a chamada do P6 só acompanha a linha nova, com o mesmo teste, e o `gh` falso ficou igual ou mais exigente.

Testes: `python3 -m unittest tests.test_fechar_checks_do_head`: 38 testes, OK. Os quatro mutantes novos cobrem a prova pedida, a base, o head e a parada; a mutação das duas specs do diff está verde no CI, e não a rodei aqui.

CI do head lido em `gh pr checks 1889`: suíte 1/10 a 10/10, instalação, verificações longas, passos, mutação e catraca verdes; os ignorados são jobs de push na develop e a cobertura informativa. Pendente, só a espera do parecer.

- ci: 7171db7a7449c3f9d126f608a0cc570c060d0b66 verde

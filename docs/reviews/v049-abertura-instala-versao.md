---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-instala-versao
commit: a834783c0edda4ef01d451d1c8785ab0127eeed0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049, PR 1587 (PR-2 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO), revalidação

Etapa E1.2921. Revalidei só o delta (H3) que o `forge-check parecer delta docs/reviews/v049-abertura-instala-versao.md` mostra: o intervalo `2128386a..a834783c`. Ele toca `bin/forge_sempre_atual.py`, `tests/test_sempre_atual.py`, `tests/mutantes/v047-sempre-atual-31.json` e as cinco specs `tests/mutantes/v049-abertura-instala-versao*.json`. O intervalo traz dois commits de conserto que eu ainda não tinha revisado: o 552d890e (E1.2912, para o A5 e o A3) e o a834783c (E1.2918, que alinha três `de` de specs à fonte e mata os dois mutantes de `bin/forge_sempre_atual.py:621` que sobreviviam). O brief pedia o delta desde 552d890e, mas o 552d890e não tinha parecer meu, então li o intervalo inteiro que a ferramenta deu.

Afrouxamento real: não. O commit recusado continua sem `em_dia` e sem virar última boa: se ficar no mesmo commit, `fechar_barrados` aplica `recusar_sha` depois do avanço. O que muda é que o avanço agora pode acontecer. Ele só chega a uma versão cujo sha confere com a tag, porque a guarda do `atualizar` que compara o sha instalado com o da tag vale também para o escopo barrado.

## Achados
- A6 (recomendado) tests/test_sempre_atual.py:1641 · O teste repete o corpo de `barrado_sem_versao_nova` (1612): chame o auxiliar. Os de 1631 e 1636 só afirmam "sem falhou", mas a docstring diz `em_dia`: afirme `em_dia` e a marca fora de `barrados`.

## Parecer
**Aprovado.**

O A5 está resolvido. `barrar_recusados` agora só devolve a lista e deixa `self.res` de fora, então o `atualizar` volta a considerar o escopo barrado. `fechar_barrados` roda depois: se o escopo avançou, a marca sai; se ficou no mesmo commit sem resultado, recebe `falhou:sha`. A sonda S3 virou o teste `test_barrado_sem_ultima_boa_recebe_a_versao_nova_conferida`, que verifica a 0.47.3 instalada, o resultado `atualizado` e a marca fora de `barrados`. O ramo "segue barrado" ficou fixado sem versão nova publicada e sem `plugin update`.

Caso de borda lido, sem achado: se o `atualizar` de um barrado falhar (`falhou:update` ou `falhou:url`), o escopo não passa pelo `voltar_recusados` naquela rodada. Ele também não fica `em_dia` nem vira última boa, e o barrado com última boa já voltou a ela na rodada em que o sha foi recusado.

O A3 está resolvido: as cinco specs têm 8, 8, 8, 8 e 7 mutantes, nenhuma acima de 8. As guardas novas (`barrados.append`, os dois ramos de `fechar_barrados` e a chamada em `fluxo`) têm um mutante por linha em `tests/mutantes/v049-abertura-instala-versao-5.json`, e cada um aponta para um teste de comportamento. Os três `de` alinhados agora têm contexto e casam um único trecho da fonte atual: o da chamada de `barrar_recusados` em `fluxo` e os dois do laço de `livres` em `v047-sempre-atual-31.json`. Os dois mutantes da linha 621 trocam por `True` a comparação da versão ou a do sha. Eles agora apontam para testes em que só a versão ou só o sha difere e não há versão nova. Com o mutante, o escopo daria `falhou:sha`.

Tamanho do delta: 19 linhas de produção, dentro do teto H1. Rodei o módulo afetado: `python3 -m unittest tests.test_sempre_atual` deu 177 testes OK. Não rodei a mutação de novo: as sete specs do diff passaram no CI deste head.

- ci: a834783c0edda4ef01d451d1c8785ab0127eeed0 verde
gh pr checks 1587 no head: tudo pass (suíte 10/10, instalação, mutação das sete specs do diff, catraca), fora `bateria (espera parecer)` pendente.

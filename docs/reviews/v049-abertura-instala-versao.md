---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-instala-versao
commit: 2128386a4912775d687cbbb56b6946357ae39ae5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049, PR 1587 (PR-2 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO), revalidação

Etapa E1.2908. Revalidação só do delta (H3): `forge-check parecer delta docs/reviews/v049-abertura-instala-versao.md`, intervalo `414fe084..2128386a`, no domínio `bin/forge_sempre_atual.py`, `changelog.d/v049-abertura-instala-versao.md`, `tests/test_sempre_atual.py` e as quatro specs `tests/mutantes/v049-abertura-instala-versao*.json`. Os commits de conserto são os da E1.2782 (falha de sha volta à última boa e barra o commit recusado) e o da E1.2789 (o `commit_da_tag` do teste roda o git com `sem_manutencao`). Os pareceres de QA e de segurança no intervalo ficam fora do domínio.

Afrouxamento real: não. A guarda do sha fecha mais do que antes, porque sem sha conferido agora também recusa. `barrados` só acrescenta recusa, e o teste removido (`test_sha_conferido_vazio_nao_barra_o_que_foi_instalado`) fixava o ramo aberto que o A2 pedia para tirar.

## Achados
- A3 (recomendado) tests/mutantes/v049-abertura-instala-versao.json:1 · Segue com 15 mutantes num arquivo. Os novos foram para os arquivos -2, -3 e -4, mas a regra de guardas do diff manda abrir o próximo depois do 8.º. Mova os 7 excedentes.
- A5 (bloqueante) bin/forge_sempre_atual.py:619 · O escopo barrado entra em `self.res` (linha 916) antes do `atualizar` (917), e a linha 663 o pula. Sem última boa, ele fica no commit não conferido para sempre: nem a versão nova conferida chega (S3). Barre o em_dia e a última boa, não o avanço; teste com 0.47.3 publicada.

## Sondas
- S3 · instalar_com_sha_em(p, "b"*40, "a"*40) sem bom, publicar("0.47.3"), nova abertura com sha "b"*40 na 0.47.2 · espera: atualizado para 0.47.3 · obtido: falhou:sha "commit recusado antes", escopo em 0.47.2, barrados mantido

## Parecer
**Reprovado** por A5.

O A1 está resolvido nos termos que pedi. Com última boa, o escopo volta a ela pelo `voltar` e o resultado continua `falhou:sha`. Sem última boa, a 2.ª abertura não dá `em_dia` e não grava `bom`. Isso está provado por testes de duas aberturas (`test_sha_recusado_sem_ultima_boa_fica_barrado_na_2a_abertura` e `test_sha_recusado_com_ultima_boa_segue_na_boa_na_2a_abertura`). O A2 está resolvido: a condição saiu e há teste do fechado sem sha. O A4 está resolvido: `test_pasta_do_cache_sem_entrada_instalada_nao_e_prova` dá `falhou:update` com a pasta do cache presente. O conserto de CI da E1.2789 está certo: o `git rev-parse` do teste passa pelo `sem_manutencao`, como os demais.

O A5 vem do próprio conserto. `barrar_recusados` chama `recusar_sha`, que grava o resultado em `self.res`. Com isso o `atualizar` deixa de considerar o escopo. A marca solta só quando muda a versão ou o sha instalado, e é justamente o `atualizar` que mudaria um dos dois. O escopo então fica preso no commit recusado, e o único caminho é o aviso de reinstalar à mão. Os testes de `barrados` com outra versão ou outro sha semeiam a mudança à mão, por isso não pegam o laço. A correção é de lógica e volta ao autor. Por exemplo: aplique a barreira depois do `atualizar`, só nos escopos que não mudaram, ou marque o barrado sem ocupar `self.res` antes do avanço. Mantenha a regra de nunca dar `em_dia` nem última boa para o commit recusado.

Mutantes: cada guarda nova (`recusar_sha`, `barrar_recusados`, `voltar_recusados`, a chamada em `fluxo` e o `barrados` no carregamento) tem mutante declarado nas specs -2 a -4. As cinco specs do diff passaram no CI. Tamanho do delta: cerca de 40 linhas de produção, dentro do teto H1. Rodei só os afetados: `AberturaInstalaATag` e `OrigemDaTag` deram 32 OK.

- ci: 2128386a4912775d687cbbb56b6946357ae39ae5 verde
gh pr checks 1587 no head: tudo pass (suíte 10/10, instalação, mutação das cinco specs), fora `bateria (espera parecer)` pendente.

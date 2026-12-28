---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-recusa-veredito-trocado
commit: 3c5bf66d7781ee1125b06f735c572b87361cc881
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049, publicar recusa aprovar o commit já reprovado (PR 1890), depois da volta

Aprovado: o A1 da rodada anterior está resolvido. O reprovado com branco sobrando no cabeçalho é publicado e o mesmo commit não recebe o aprovado. Julguei só o que mudou desde `e00b2d345c6189eddb9ff766ef2984101b9d64fe`.

afrouxamento real: não. A volta só faz a leitura do cabeçalho ignorar o branco nas pontas do valor e das linhas `---`, como a conferência de antes de publicar já fazia. Há entrada que antes era recusada na leitura e agora é aceita (parecer com esse branco, inclusive `afrouxa: não` com espaço sobrando, que a catraca lê), mas o significado é o do mesmo texto sem o branco, que já era aceito; commit, branch, pedido, tipo e veredito diferentes seguem recusados.

- ci: 3c5bf66d7781ee1125b06f735c572b87361cc881 verde

## Achados
- A2 (recomendado) bin/forge_pareceres.py:535 · Status anterior sem `description` nem `target_url` gera a recusa "já tem parecer-review `None` publicado (None)". A saída (commit novo) está certa, mas o leitor não sabe o que foi lido. Vem da rodada anterior; vira cartão.

## Casos do A1 repetidos (comando `parecer publicar`, `gh` falso)
Sonda do QA: publica o reprovado com a linha `branch:` indicada e depois o aprovado normal, mesmo papel e commit. "Antes" é `bin/forge_pareceres.py` de `e00b2d345`.

| Linha `branch:` do reprovado | Antes: rc do aprovado | Head: rc do aprovado |
|---|---|---|
| 2 espaços após os dois pontos | 0 | 1 |
| espaço no fim | 0 | 1 |
| tab no fim | 0 | 1 |
| NBSP, form feed ou U+2028 no fim | 0 | 1 |
| limpa, sem espaço após os dois pontos ou tab no lugar do espaço (controles) | 1 | 1 |

No head, em todas as linhas acima o reprovado sai com rc 0, o único status do papel é `failure` e a tentativa de aprovar não grava nada. Com fim de linha CRLF no reprovado, o head também recusa o aprovado.

## Parecer normal, sem branco sobrando
- Publicação e leitura de um aprovado normal, no head e em `e00b2d345`: mesma saída, mesmos statuses (contexto, estado e descrição) e mesmo veredito lido.
- 4333 documentos com frontmatter em `docs/reviews`, `docs/qa`, `docs/security` e `docs/devops`: nenhum é lido de forma diferente de `e00b2d345`, e nenhum dos aceitos pelo `ler_frontmatter` difere dele em commit, branch, pedido, tipo ou parecer.
- Variações aleatórias de branco e pontuação no cabeçalho (semente fixa, 200000 tentativas): 61935 aceitas pelo `ler_frontmatter`, nenhuma com um desses cinco campos lido com outro valor.

## Critério → teste → resultado
| Critério | Teste (`tests/test_forge_pareceres.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Reprovado com branco sobrando não vira aprovado | `Comando.test_branco_no_cabecalho_do_reprovado_nao_deixa_aprovar` | 7 grafias do cabeçalho | passou |
| O publicar e o forge-check leem os mesmos campos | `Frontmatter.test_mesma_leitura_do_forge_check` | sem abertura, sem fecho, vazio | passou |
| Outra branch segue de outra, mesmo com branco | `VereditoTrocado.test_outra_branch_com_espaco_sobrando_segue_de_outra` | branco no valor | passou |
| Branco não esconde campo diferente | `Ler.test_branco_sobrando_nao_esconde_campo_diferente` | branch, veredito, commit | passou |
| A leitura vale pelo veredito do texto | `Ler.test_cabecalho_com_branco_sobrando_vale_pelo_veredito_dele` | aprovado e reprovado | passou |

## Cenários e resultado real
- Os 5 testes novos da volta no head: `Ran 5 tests`, `OK`.
- Vermelho antes do verde: cópia do head com `bin/forge_pareceres.py` de `e00b2d345`, os mesmos 5 testes: `FAILED (failures=27)`, contando os subtestes (`AssertionError: 0 != 1 : parecer publicado: parecer-review aprovado`; `None != 'reprovado'`). O teste de outra branch e o de campo diferente passam antes e depois: guardam o que não podia mudar. Rodado à mão, porque o `forge-testes --vermelho` roda o módulo inteiro e o brief limita aos testes novos.
- Mutação: no CI do head, os 3 jobs `mutação (specs do diff)` passaram (`tests/mutantes/v049-publicar-veredito.json`, `v049-publicar-veredito-2.json` e `v0481-f1-parecer-fora-2.json`). Não li os logs, só o estado dos jobs.
- Cobertura: `forge-mutante --cobertura --base e00b2d345c6189eddb9ff766ef2984101b9d64fe` lista a condição mudada (`bin/forge_pareceres.py:223`) como coberta; o corte das pontas do valor (linha 226) também tem mutante declarado.
- CI no head: 10 partes da suíte, teto de pulados, mutação e instalação verdes; pendentes só a espera do parecer e a do rótulo.
- Nenhuma publicação de prova no GitHub real. Acessibilidade e E2E: não se aplicam (sem tela).

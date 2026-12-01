---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p4-preview
commit: abc46418dfee53e73b219c2d15ff881614dcc7af
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (BP15 P4, preview por PR no modelo de CI dos projetos, PR 1115, revalidação da volta 1, E14.1188)

Revalidação (H3, `R-REVIEW`): li só o delta de `forge-check parecer delta docs/reviews/v048-bp15-p4-preview.md`, intervalo `61a0d8eb..abc46418`, domínio código e testes: `templates/projeto/.github/workflows/ci.yml` (o `du` do teto e o comentário), `tests/test_modelo_ci.py` (5 casos novos na classe `Preview`), `tests/mutantes/v048-bp15-p4-preview-2.json` (4 mutantes) e `changelog.d/v048-bp15-p4-preview.md`. A 1.ª rodada (head 61a0d8eb, aprovada) fica como estava.

## Verificação
- ci: abc46418dfee53e73b219c2d15ff881614dcc7af verde
- `gh pr checks 1115` no head abc46418: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest tests.test_modelo_ci`: 35 testes, OK (30 da 1.ª rodada e 5 novos).
- `bin/forge-mutante tests/mutantes/v048-bp15-p4-preview-2.json`: os 4 morreram (sem `-L` e sem `--apparent-size` em `ci.yml:84`, sem a cláusula do evento em `ci.yml:77`, sem o `--` em `ci.yml:84`); os 7 de `tests/mutantes/v048-bp15-p4-preview.json` seguem todos mortos nas linhas novas.
- `bin/forge-mutante --cobertura --base 61a0d8eb`: rc 0, `não coberto: templates/projeto/.github/workflows/ci.yml` (a ferramenta não extrai guarda de YAML, como na 1.ª rodada); conferi à mão: a única linha de guarda mudada é o `du ... || { ...; exit 1; }` da 84, com 3 mutantes sobre ela (link, tamanho aparente, `--`), e o quarto fecha a cláusula do evento na 77.

## O delta
- A1 da 1.ª rodada resolvido: `du -sLm --apparent-size -- "$PASTA"` (`ci.yml:84`) segue link, dentro da pasta (`test_link_dentro_da_pasta_conta_o_apontado`) e na própria pasta, arquivo ou diretório (`test_pasta_que_e_link_conta_o_apontado`), e conta o tamanho aparente, então arquivo esparso de 500 MB passa a contar 500 (`test_arquivo_esparso_conta_o_tamanho_aparente`). Os testes rodam o script real do passo com `bash -e` e ambiente limpo, ramo de falha por comportamento.
- `--apparent-size` é do `du` do GNU; o job roda em `ubuntu-latest` (`ci.yml:60`), então vale. Sonda à parte: link em ciclo (`dist/up -> ..`) não trava nem falha o `du -L` (rc 0), que detecta o ciclo.
- `test_push_nao_roda_nem_com_o_repositorio_igual` isola a cláusula do evento (o contexto `PR_PROPRIO` mantém o repositório igual), e o mutante que tira essa cláusula (`ci.yml:77`) morre por ele: ela sozinha barra o push.
- `test_pasta_com_nome_de_opcao_e_medida` mostra o `--` protegendo pasta que começa com `-`; o mutante que tira o `--` (`ci.yml:84`) morre.
- Tamanho (H1): 1 linha de código mudada no `ci.yml` (mais 1 de comentário); dentro do teto. O fragmento do changelog acompanha (11 mutantes, link e tamanho aparente).

## Parecer
Aprovado. O delta corrige o A1 da 1.ª rodada (o teto agora mede o que o envio manda: segue link e conta o tamanho aparente), cada linha de guarda mudada tem mutante morto e teste do ramo de falha, e o CI do head está verde. Nada bloqueia nem fica recomendado neste delta.

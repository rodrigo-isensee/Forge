---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-neutro
commit: 86cfe853e49d9faa8006ffd030db4046f592fb90
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.256, PR 996, 1.ª rodada no head 86cfe853)

Escopo: o `git()` único de `bin/forge-check` com `GIT_NEUTRO` e os filtros da config zerados por `--config-env` (G1 de SEG-GIT-FORA-DO-SANDBOX, E14.184); `tests/test_git_neutro.py`; 12 mutantes; merge da develop em `bin/forge-testes`; custo do corpus.

## Achados
- A1 (bloqueante) tests/test_git_neutro.py:31 · O CI do head reprova `test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico`: o `env_limpo()` do teste novo não é montado com `ambiente_git.sem_manutencao` (ponto único). Monte o env da montagem por ele.
- A2 (bloqueante) tests/apoio_volta_unica.py:236 · O CI do head reprova `test_hooks_volta_corpus.test_corpus_nos_dois_hooks`: 6092098 passos, acima do teto 6090474. A medida foi tirada sobre a develop em 9aace7c8, antes do merge de 62d6f42f. Meça de novo no head e registre a prova.
- A3 (bloqueante) tests/test_fechar_corte.py:41 · O falso casa `"$1 $3 $4" = "-C diff --numstat"` por posição. Com o GIT_NEUTRO e os --config-env antes do subcomando, o numstat_falha não dispara e test_marca_que_nao_mede_nao_envia dá 0 != 1 (verde na base 62d6f42f). O falso deve achar o subcomando depois das opções.

## Sondas
- S1 · python3 -m unittest tests.test_fechar_corte.Corte.test_marca_que_nao_mede_nao_envia no head 86cfe853 e na base 62d6f42f · espera: OK nos dois · obtido: FAIL no head (0 != 1, fim: código 0), OK na base

## Leitura (regras "leitura" do praticas.md que alcançam o diff)
- Faz o que o G1 pede (fsmonitor, ganchos, filtros clean/smudge/process/required). O `--config-env` com valor vazio desliga o driver (o git ignora comando vazio), e o nome com `=` passa porque o git corta no último `=`. A leitura falha fechada (128 sem rodar).
- `GIT_SEM_FILTRO` não inclui subcomandos que passam conteúdo pelo clean ou smudge (`status`, `diff`, `add`, `checkout` e `commit` leem). Os `diff` com patch já levam `--no-ext-diff --no-textconv`.
- Tamanho: 32 linhas de código em `bin/forge-check` e um comportamento só, dentro do H1. O merge em `bin/forge-testes` só acrescenta `test_git_neutro` e mantém as entradas da develop.
- A segurança fica no parecer do `security-engineer` (`R-SEGURANCA`) e não é refeita aqui.

## Verificadores
- `python3 -m unittest tests.test_git_neutro`: 8 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-git-neutro.json tests/mutantes/v048-git-neutro-2.json`: M1 a M12 morreram. O M4 morre por erro (TypeError de `*None`), não por asserção, e segue falhando fechado.
- CI do head 86cfe853 (PR 996): vermelho. Falham as partes 1/5 (`test_fechar_corte`), 3/5 (`test_ambiente_git`) e 4/5 (`test_hooks_volta_corpus`). Sem `- ci: ... verde`.

## Parecer
Reprovado. O código do `git()` está correto e dentro do escopo, mas o CI do head está vermelho por três defeitos provados que o diff causa (A1 a A3). Os três se corrigem nos testes e na medida, sem mudar a lógica do `bin/forge-check`. Na volta, a revalidação lê o delta (`forge-check parecer delta`) e o CI verde do novo head.

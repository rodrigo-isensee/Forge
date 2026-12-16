---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 5cf7020267433e1fbee3195a1e901284ce1dbdf5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2522)

Revalidação (H3) do review de 9d2ebc6 no head 5cf7020, só o delta. Instância distinta do autor (tech-lead-1284/1296).

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo 9d2ebc68..f88c7c67, domínio código e testes): `bin/forge-check`, `changelog.d/v049-selar-repositorio.md`, `skills/checagem-do-brief/por-tema.md`, `tests/mutantes/v049-selar-repositorio.json`, `-3.json`, `-4.json`, `tests/test_selo_repositorio.py`. O código entrou em 1d254b5a..5cf70202 (3 commits: fix, test, docs); f88c7c6 e c838584 só trazem pareceres de segurança e QA.

## Achados
- A1 (recomendado) bin/forge-check:11429 · `COPIA_NO_CODIGO` lê o brief inteiro: brief sem `Repositório:` que cite a forma `git -C <repo> worktree add ...` como exemplo reprova o selo (S1); ancorar no texto de `linha_da_copia_local` evita.

## Sondas
- S1 · `repositorio_do_brief` com cabeçalho sem `Repositório:` e, nas Decisões, `` `git -C <repo> worktree add --no-track -b <b> <destino>` `` · espera: (raiz, refs/remotes/origin/, None) · obtido: (None, None, "base: o corpo cria a cópia com `git -C` e o cabeçalho não tem a linha `Repositório:`...")

## Parecer
Aprovado. Os achados da rodada anterior foram resolvidos:
- A1 anterior (head e `--desde` das linhas `forge-check entrega` sem teste): o caso `EntregaNoCodigo.test_head_e_desde_no_codigo` cobre os dois, com uma conferida de fora da branch no `## Histórico` (nunca o Desde, E12). Os dois últimos mutantes de `tests/mutantes/v049-selar-repositorio-3.json` são exatamente a troca `repo` -> `raiz` da minha sonda; rodei os dois à mão aqui e os dois morrem (FAILED, failures=1), e o arquivo foi restaurado (`git status` limpo).
- A2 anterior (`Repositório:` inválido sem aviso no hook `agentes`): `brief_vencido` agora devolve as correções ou, sem elas, `avisos_do_repositorio`, que só lê o motivo de `repositorio_do_brief`. Ainda só de leitura e sem barrar (D3). `test_brief_vencido_avisa_a_pasta_do_codigo_que_sumiu` prova os dois lados (vazio com a pasta presente, 1 aviso depois do `rmtree`); os mutantes de `avisos_do_repositorio` (`-3.json`) e os dois de `brief_vencido` (`-4.json`) guardam o aviso e as correções que já existiam.

O resto do delta:
- `repositorio_do_brief` cruza a linha `Repositório:` com a cópia do corpo (`git -C <repo> worktree add`): sem a linha ou com outro repositório, reprova fechado. Os dois lados vêm em realpath (o `repo` de `repositorio_do_codigo` já sai resolvido), então link simbólico não diverge à toa. Os casos `test_s1_...` e `test_s3_...` de `CabecalhoECorpo` (das sondas da segurança) cobrem os dois casos e conferem que o brief não é regravado. Os testes antigos que esperavam "não calculei o sha" passam a esperar a reprova nova, que chega mais cedo, e nada se afrouxa.
- `copia_no_sha` leva o Revisar-sha regravado ao sha da linha `worktree add` e ao sufixo `-parecer-<papel>-<sha12>`. A guarda `SHA40.match(antigo)` impede usar um valor digitado como padrão de regex (só hexadecimal entra no `rf""`) e deixa intacto o brief cujo Revisar-sha era ausente ou inválido. O lookahead `(?![0-9a-f])` evita trocar um prefixo mais longo. O caso `test_s2_a_branch_que_anda_leva_o_corpo_junto` confere as 2 ocorrências e a ausência do sha velho.
- Specs: os mutantes das guardas `not valores`, `len(valores) > 1` e `if motivo` (`tests/mutantes/v049-selar-repositorio.json`) foram reapontados para os casos que de fato isolam cada guarda (com a cópia no corpo, a guarda nova reprova antes). Há um mutante por linha de guarda nova (11440, 11448, `copia_no_sha`, `avisos_do_repositorio`, `brief_vencido`), dividido em `-3.json` (8) e `-4.json` (2) pelo teto de 8.
- Documentação (`por-tema.md`) e changelog batem com o código.

Rodado aqui, com ambiente limpo: `python3 -m unittest tests.test_selo_repositorio`, 23 casos, OK; `tests.test_selo_e_entrega.Hook`, 11 casos, OK. Tamanho do delta: cerca de 25 linhas de código em `bin/forge-check`, um comportamento (selo coerente entre cabeçalho e corpo), dentro do H1. Commits em Conventional Commits. A segurança tem parecer próprio (`R-SEGURANCA`).

- ci: 5cf7020267433e1fbee3195a1e901284ce1dbdf5 verde
Run `CI` 49762373777 no head, success: suíte 10/10, as 4 specs de mutação do diff, instalação, verificações longas e `bateria (pareceres)`. O `catraca (conferência)` vermelho do run 49762373415 foi resolvido pelo run 49762388579 da Catraca no mesmo sha, que passou. O `CI` vermelho de f88c7c6 é o `bateria (pareceres)` do parecer de segurança reprovado, fora do código.

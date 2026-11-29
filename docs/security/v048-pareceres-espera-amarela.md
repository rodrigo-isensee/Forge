---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-espera-amarela
commit: 3d77cc5cef8668d23c86444efb9dcb363b1cf6c9
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1031, PARECERES-ESPERA-AMARELA, E14.523, 1ª rodada)

Revisado: `dd5bbbeb..3d77cc5c` (tests/catraca.py `volta_do_autor` e o chamador, tests/test_catraca.py E1 a E7, mutantes, docs/protecao-de-branch.md, fragmento).

- ci: 3d77cc5cef8668d23c86444efb9dcb363b1cf6c9 vermelho (run 46298151182, "suíte (python 3.12, parte 5/5)" fail; parte 1/5 ainda pendente na leitura)

## Gatilhos
Gatilhos: controle do Forge (portão de merge: check exigido `bateria` via `--modo pareceres` da catraca).

## Achados
- A1 (bloqueante) tests/test_catraca.py:4938 · CI do head vermelho: test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece falha com "(a) tests/test_catraca.py · README.md: 2 linhas, a lista diz 1"; o README.md citado no teste novo não está na lista da guarda.
- A2 (recomendado) tests/catraca.py:2158 · a volta é decidida pelos nomes de cada commit (`log`), não pelo delta líquido: commit de código seguido do revert dele deixa a árvore igual à revisada e mesmo assim o reprovado sai espera (S1); cruzar com `git diff --name-only <commit> <head>`.

## Sondas
- S1 · repo novo: develop(hooks.py=1) → pr: commit R (hooks.py=2), commit (hooks.py=3), git revert HEAD; git diff --stat R HEAD vazio; volta_do_autor(repo, fc, "ped", R, "HEAD", "develop") · espera: False (árvore igual à revisada) · obtido: True

## Detalhe dos achados
Foco pedido: nenhum caminho deixa o reprovado do head revisado (nem `commit:` de outra branch, nem código só do merge da base) sair como espera. Conferido em `tests/catraca.py:2145-2162`:
- `commit:` igual ao head (40 ou abreviado): `sha..topo` vazio, `any()` de vazio é False (teste `test_reprovado_que_cita_o_head_sai_1`). Parecer commitado depois do head revisado toca só `docs/security/` etc. (livres do pedido) e não conta.
- `commit:` fora da história do head: `merge-base --is-ancestor` recusa (`test_reprovado_de_commit_fora_da_branch_sai_1`).
- Merge da base: `--no-merges` tira o commit de merge e `^<base efetiva>` tira os commits da base; no CI a base é `HEAD^1` do merge (a develop atual) e `base_efetiva` é o merge-base, que contém tudo o que já veio da develop (`test_reprovado_com_so_merge_da_base_depois_sai_1`). Um merge "maligno" (código só no commit de merge) fica fora do `log` e cai no vermelho: falha fechada.
- `commit:` fora do formato não chega ao git (regex `COMMIT` 7 a 40 hex, sem injeção de opção: `test_commit_do_parecer_fora_do_formato_nao_chega_ao_git`); falha de `rev-parse`, `merge-base` ou `log` devolve False (`test_volta_do_autor_com_git_que_falha_e_defeito`); `base` inexistente faz o `log` falhar: False.
- A decisão não lê texto livre do parecer: só `parecer` e `commit:` do frontmatter.
- Espera continua barrando o merge: rc 3 deixa o check exigido `bateria` pendente (`.github/workflows/ci.yml:577-581`), e o CI roda o script da base, então esta mudança só vale depois de entrar na develop.

A1. Evidência: log do job 141456803815, linha `AssertionError: Lists differ: ['(a) tests/test_catraca.py · README.md: 2 linhas, a lista diz 1'] != []`; a 2.ª citação é a do teste novo em tests/test_catraca.py:4938. Não é caminho de ataque, é defeito provado pelo CI: o brief só aprova com o CI do Revisar-sha verde. Correção mínima: atualizar a lista da guarda de `test_reval_delta` (contagem de citações de README.md em tests/test_catraca.py) ou trocar o caminho de texto do teste E2 por outro do `TEXTO` já listado. Esforço P. Dono: forge:tech-lead (autor).

A2. Evidência: tests/catraca.py:2158-2162 e S1. Caminho: o autor (ou qualquer commit não merge na branch) faz um commit em arquivo fora dos livres e o reverte; o head muda, a árvore volta à revisada, e o reprovado vira espera (amarelo) em vez de vermelho. Não libera o merge (espera segue pendente e o parecer novo é exigido), por isso não bloqueia; mas contraria "vermelho só com reprovado do head revisado" no caso de árvore idêntica, e o sinal amarelo engana quem triagem a fila. Severidade baixa. Correção mínima: depois do `log`, exigir que ao menos um dos nomes também apareça em `git diff --name-only <sha> <topo>` (delta líquido; falha do `diff` devolve False), com um teste do par commit e revert saindo rc 1. Esforço P. Dono: forge:tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado localmente: `python3 -m unittest tests.test_catraca.EsperaNaoEVermelho` (38 testes, OK) e a sonda S1. Ferramentas de varredura não se aplicam ao delta (só código de teste e controle em biblioteca padrão, sem dependência nova nem segredo).

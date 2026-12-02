---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-lista-da-main
commit: fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-rotulo-lista-da-main, #1123, E14.1268)

1.ª rodada no head fbb3cb8f, só o diff contra a develop (`git diff 7bdba426...fbb3cb8f`, o Base-sha do brief). Item E14.1206 (FORGE-ROTULO-PELO-TIME R3, ADR 0018).

- ci: fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69 verde
- `gh pr checks 1123`: runs 46805038053 (CI) e 46805038062 (Catraca), os dois com `headSha` fbb3cb8f e `completed success`; suíte 1/10 a 10/10, verificações longas, passos, instalação e teto de pulados em `pass`; `catraca (espera rótulo)` é a espera do rótulo do dono, fora da linha ci (G3).

## O que o diff faz
- `bin/forge-fechar:1805` `item_da_lista`: monta `- #<n> · motivo: <m> · pedido: <p>` a partir de `[afrouxa-regra: <m>]` e `(<pedido> E<n>...)` no título; sem um dos dois, escreve uma linha fora da forma, que pede o preenchimento à mão, e avisa no stderr.
- `bin/forge-fechar:1817` `itens_com_rotulo`: a consulta traz o `title` e usa `-` no lugar do oid nulo (o título não escorrega para o oid no `read`); a lista sai no corpo do PR da main também com item não lido.
- `tests/catraca.py:1709` `LIMITE_DA_LEVA = 100` na lista dos rotulados (a 0.48.6 citou 22 e parou em 20; `LIMITE_CANDIDATOS` segue para o S-16).
- `tests/catraca.py:1899-1956`: `ITEM_DA_LISTA`, `rotulado_da_versao`, `faltas_da_lista_da_main` e `conferir_lista_da_main`, chamada em `main` depois do rc, no modo `regras`; falta na lista vira rc 1.
- `tests/apoio_volta_unica.py:264`: teto do corpus em 6719400, com a prova em `tests/provas/v0479-corpus-custo.md`.

## Pontos que o brief pediu
1. **Falha fechada.** Git ausente ou que falha: `cod` diferente de zero vira `incompleta (não li o git, ...)` (`tests/catraca.py:1918`), e a exceção do `subprocess` cai no `except Exception` de `conferir_lista_da_main` (`:1949`) como `incompleta (<tipo>)`. API sem resposta: `pr_atual()` em None leva a base ao `GITHUB_BASE_REF` só com `FonteGithub` (`:1944`) e a `faltas_da_lista_da_main` recusa o `pr` que não é dict; o PR citado que a API não devolve é falta com o número (`:1928`). Mais de 100 citados: falta `incompleta (limite)` (`:1922`), sem cortar a lista calada. O `catraca.yml` sempre passa `GITHUB_TOKEN` e `PR_NUMBER` no `pull_request`, então o ramo "sem fonte, nada confere" fica só para local e testes. Cada caso tem teste de comportamento (`ListaDaMain.test_leitura_que_falha_barra`, `test_api_sem_o_pr_atual_decide_pela_base_do_actions`).
2. **Contrato forge-fechar × ITEM_DA_LISTA.** A linha do `item_da_lista` casa com `^- #(\d+) · motivo: \S.* · pedido: \S+[ \t\r]*$`: o motivo sai sem espaço nas pontas (motivo só de espaços cai na linha de preenchimento), o pedido vem de `[A-Za-z0-9.-]+`, nunca vazio, e a linha de preenchimento não casa de propósito. `test_fechar_corte.Corte.test_lista_da_main_traz_motivo_e_pedido_de_cada_item` roda o `forge-fechar --corte` e aplica o próprio `catraca.ITEM_DA_LISTA` ao corpo gerado: as 22 linhas valem e as três de preenchimento não. O gh falso entrega as linhas já no formato `n oid título` do `--jq`, sem afrouxar a regra (checklist 12).
3. **Merge com o #1122 em `tests/catraca.py`.** O #1122 (bd423c0d) entrou pelo ebfec14c sem conflito (`git show --cc ebfec14c -- tests/catraca.py` vazio; `git merge-tree --write-tree 10fb2b23 bd423c0d` limpo). No head estão os dois lados: `violacoes_do_tamanho` (`:2180`) e a chamada dela no `pr-texto` (`:2539`), a classe `TamanhoNoTextoDoPr` em `tests/test_catraca.py:2681`, e o `LIMITE_DA_LEVA` e a lista da main deste PR. O `git diff 7bdba426 fbb3cb8f -- tests/catraca.py` só soma e troca `LIMITE_CANDIDATOS` por `LIMITE_DA_LEVA` nas três linhas dos rotulados, sem tirar nada da develop. O merge com a develop atual (41d07b80) também sai limpo.
4. **Teto do corpus em 6719400.** A develop em 7bdba426 e em 41d07b80 tem 6719304; 6719304 + 96 = 6719400, igual à medida da máquina do autor e à conta do CI do ebfec14c (6719568 - 460 = 6719108 = 6719012 + 96). A DECISÃO DO TIME de 02/12 01:40 está no Histórico do pedido (linha 3009) e na prova; +0,0014%, na alçada do time.

## Checklist (leitura)
1. Escopo: as três coisas do item (lista com motivo e pedido, catraca conferindo, leitura além de 20) e nada além.
2. Regras: R-CONTRIB e a Emenda ROTULO-PELO-TIME do ADR 0018 citadas na mensagem da falta; a catraca roda o script da base (`catraca.yml`), então a conferência vale a partir do primeiro PR da main cuja base já traz este código (comportamento de toda mudança da catraca, sem achado).
3. Tamanho (H1): cerca de 90 linhas de código somadas em `bin/forge-fechar` e `tests/catraca.py`, um comportamento.
4. Guardas: um mutante por linha de guarda mudada (M1 a M16, M18, M19, e o M15 realinhado do `acelera-p3c-rotulados-funcao`), cada um com teste do ramo de falha. Rodados por mim no head: `forge-mutante` nas três specs do pedido, 18 de 18 morreram (o M13 pelo erro do teste sob o mutante, que passa sem ele); `--ids M15` do `acelera-p3c-rotulados-funcao`, morreu. `forge-mutante --cobertura --base 7bdba426`: toda guarda de `tests/catraca.py` coberta ou isenta, com as duas isenções equivalentes justificadas; `bin/forge-fechar` aparece como não coberto pela ferramenta, mas o M15 e o M16 cobrem as duas guardas novas dele.
5. Testes afetados, rodados por mim: `tests.test_catraca.ListaDaMain`, `tests.test_catraca.RotuladosDaLeva` e `tests.test_fechar_corte.Corte`, 53 testes OK.
6. Commits: Conventional Commits em português, código, mutantes e teto separados; dois merges da develop, o segundo para recalibrar o teto depois do #1124 (dependência, R-FLUXO).

## Achados
- A1 (recomendado) tests/catraca.py:1928 · Todo #n dos assuntos vira GET em /pulls/n; um número de issue (o repositório tem a #961) dá 404 e a lista fica incompleta sem saída pelo corpo. Cartão: tratar 404 como "não é PR" e só falha de rede como falta.

## Parecer
Aprovado. O diff faz o que o item pede, a falha fechada cobre git, API e limite com teste de comportamento, o contrato entre o `forge-fechar` e a catraca é provado pelo próprio regex no teste do corte, o merge com o #1122 manteve os dois lados e o teto segue a decisão do time. O A1 é recomendado: hoje nenhum assunto da história cita issue (cruzei os 594 números citados na develop com a lista de issues), então não há gatilho, e vira cartão depois do merge.

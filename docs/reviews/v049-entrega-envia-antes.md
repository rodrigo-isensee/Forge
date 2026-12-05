---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-envia-antes
commit: 2de76ecc2ae67ba1d6f8dd5d117cf7eac2a74c9f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1226, entrega envia antes, E1.525)

PR 0 do desenho ENTREGA-POR-BRANCH-RESTO (`docs/arquitetura/v049-entrega-por-branch-resto.md`, pasta de controle): só teste, sem mudança de comportamento. Diff `5a46ed6f..2de76ecc`: `tests/test_selo_e_entrega.py` (+12), `tests/test_conferida_por_branch.py` (+2) e o fragmento `changelog.d/v049-entrega-envia-antes.md` (+2).

## CI
- ci: 2de76ecc2ae67ba1d6f8dd5d117cf7eac2a74c9f verde
Runs CI, Catraca e Obsoletas do head 2de76ecc concluídos com sucesso (`gh run list --branch melhoria/v049-entrega-envia-antes`); no descendente 8fcc8164 (parecer de QA), todos os checks verdes fora `bateria (espera parecer)`, que aguarda este parecer. Suíte não rerrodada.

## Desenho contra o código
- O desenho pede `enviar()` na base de cada arquivo que grava e o `origin` nu local (sem rede, R-CUSTO). `Repositorio.enviar()` (tests/test_selo_e_entrega.py:129) faz `git push origin <branch>:refs/heads/<branch>` ao repositório nu que o `setUp` já cria (linhas 61 e 70); `ConferidaDeOutroItem` herda dele, então não precisou de origin novo.
- Cada `enviar()` vem logo antes do `entrega --pedido ... --branch ... --etapa` que grava (sem `--sem-gravar` nem `--so-leitura`), depois do último commit, então a ponta enviada é o head conferido.
- Completude fora dos dois arquivos: as outras chamadas da forma `--pedido` (test_conf_escopo, test_forge_check_entrega, test_t1_codigo_sem_teste, test_volta_alinhada, test_conferencia_dois_pedidos, test_comparar, test_meta85_entrega) usam `--sem-gravar`, `--so-leitura` ou só testam recusa de opção; as da forma `--base` não passam por `cmd_entrega_conferir`.
- Medida conferida por sonda local (não commitada, desfeita com `git checkout`): em `cmd_entrega_conferir`, recusar a gravação quando `remoto_da_branch` não devolve `(head, True)`, a regra do PR 1. Com os testes da base 5a46ed6f: 22 falhas, todas nos 2 arquivos, a mesma medida do autor. Com os testes do head 2de76ecc: 217 testes OK. Sem a sonda, 217 OK.
- Tamanho (H1): 0 linhas de código; 14 de teste e 2 de changelog. Um comportamento só.
- Arquivo travado: o diff não toca `hooks/` nem `.githooks/`; não há trecho do dono a conferir neste PR.
- Guardas: nenhuma guarda de código mudada, sem mutante a declarar.
- Commit único, Conventional Commits em português, com o fragmento de changelog e sem edição do `CHANGELOG.md`.

## Testes rodados
`LC_ALL=C.UTF-8 python3 -m unittest tests.test_selo_e_entrega tests.test_conferida_por_branch`: 217 testes OK no head (sem sonda e com sonda).

## Sondas

## Parecer
Aprovado. O PR faz o que o desenho pede, nem mais nem menos: os 22 testes que gravavam a entrega sem a branch enviada passam a enviá-la ao origin local, e a sonda com a regra do PR 1 mostra que nenhum ficou de fora nos dois arquivos. Nada a ajustar.

---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: c1aa1f0b52a1dd1a51951c7e073f41c23fd7fa9b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048

Review da 1.ª rodada do PR 1099 (E14.1052), só o diff contra a `develop` (Base-sha e71f97ba..c1aa1f0b): `bin/forge-check` (+50/-3 em `linhas_de_entrega` e três funções novas), 13 testes novos em `tests/test_conferencia_dois_pedidos.py`, 14 mutantes novos em `tests/mutantes/v048-entrega-pareceres-certos{,-2}.json`, 6 mutantes antigos realinhados e o fragmento `changelog.d/v048-entrega-pareceres-certos.md`. Tamanho dentro do H1 (53 linhas de código, um comportamento: o que a conferência reconhece como parecer).

## Achados
- A1 (recomendado) bin/forge-check:3474 · `parecer_sem_peso` ancora só no brief selado do portão, sem conferir o `commit:` do parecer contra o `Revisar-sha:` desse brief nem o `veredito_trocado`; como o portão não pesa, não bloqueia, mas exigir o mesmo `commit:` fecharia o parecer forjado sob um portão já chamado.

## Parecer
Aprovado. As duas perguntas do brief:

- **Nada aceita parecer de outra branch.** `parecer_ancorado` só repassa ao `parecer_de_portao_da_branch` de antes, que exige `branch:` igual e o `commit:` entre os `Revisar-sha:` de `revisados_selados(..., branch, p, t)`; `parecer_sem_peso` confere `fm["branch"] != branch` (EPC-M2) e o selo pela mesma `revisados_selados` com a branch; `pedidos_que_se_reconhecem` só junta pedidos de `etapas_dos_briefs_da_branch(raiz, branch)`, isto é, com brief cuja `Branch:` é a conferida. Testes: `test_parecer_da_release_de_outra_branch_segue_fora` e `test_parecer_de_outra_branch_ou_de_outro_pedido_segue_fora`.
- **Nada afrouxa sem âncora.** O M2 só deixa passar `ancorado or sem_peso`; os dois exigem brief selado do portão (registro do Jarvis), não frontmatter do autor. `ancorado` mantém o `veredito_trocado` desde o Base-sha. `sem_peso` cai fechado: portão exigido pela classe (e a classe que falha vale C) segue fora (EPC-M4, `test_parecer_de_portao_exigido_segue_fora`), portão não chamado segue fora (`test_portao_nao_chamado_segue_fora`), sem frontmatter segue fora. O par release e código não abre o caso de dois pedidos de código (`test_parecer_de_outro_pedido_de_codigo_segue_fora`), que fica no CONFERENCIA-DOIS-PEDIDOS. Fora da etapa de código, `de_portao` é falso e nada muda (`test_fora_da_etapa_de_codigo_nem_ancorado_nem_sem_peso`).
- **Mutantes realinhados.** Os 6 trocam só `de`/`para` para a linha nova com o mesmo sentido (etapa, `shas`, `qa`, `base_sha`→`de`, `continue`→`return True`), com a mesma lista de testes; nenhum afrouxa.
- **Legibilidade.** `de_portao`, `ancorado` e `sem_peso` calculados uma vez antes da cadeia de `elif` deixam o M2 e o anexo do portão lendo o mesmo valor; `functools.cache` evita reler briefs e a classe por arquivo.

Rodei (no head c1aa1f0b, cópia própria):
- `python3 -m unittest tests.test_conferencia_dois_pedidos`: "Ran 32 tests in 44.582s · OK".
- `bin/forge-mutante --processos 1 --base e71f97ba... tests/mutantes/v048-entrega-pareceres-certos.json tests/mutantes/v048-entrega-pareceres-certos-2.json`: EPC-M1 a EPC-M14 "morreu", rc 0.
- `bin/forge-mutante --cobertura --base e71f97ba...`: toda linha mudada "coberta"; a condição do `elif` antigo "isenta" com o motivo (foi para `de_portao`/`ancorado`); rc 0. `--conferir`: "o trecho de cada spec do diff está no lugar".

CI (`gh pr checks 1099`, head c1aa1f0b, runs 46644263702 e 46644263693):
- Verdes: as 10 partes da suíte (3.12), `teto de pulados (python 3.12)`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (espera parecer)`, `instalação (python 3.14)` e `árvore já provada na develop`; os de push na develop vêm pulados.
- Vermelhos que esperam o rótulo e ficam fora do G3: `catraca (conferência)` (R-CONFORMIDADE: mudança em `bin/forge-check`; o log diz que a API não respondeu e vale como sem rótulo) e `catraca`, que a agrega.

- ci: c1aa1f0b52a1dd1a51951c7e073f41c23fd7fa9b verde

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-specs-no-lugar
commit: aae0ce1c9d33cc282992c5f2590a5238cab3f752
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049-specs-no-lugar (E1.1269, PR 1379)

- ci: aae0ce1c9d33cc282992c5f2590a5238cab3f752 verde

Run 48472319586 (CI) do head: instalação, suíte 1 a 10, bateria (passos, python 3.14, verificações longas), teto de pulados e árvore já provada em `success`; Catraca (48472319468) em `success`. Não rerrodei a suíte.

## O que conferi
- **Âncora na ocorrência certa.** Para cada um dos 9 mutantes, procurei o `de` velho no commit que criou a spec (1 ocorrência em todos, fora o M2 de hooks-corpus-rapido, 0) e o `de` novo no head (1 ocorrência em todos), com a função que o contém. Em todos, a função é a mesma da criação ou a herdeira dela: M14 de t1-conf-escopo (75822b7c, `cmd_entrega`) cai em `linhas_de_entrega`, e o comentário `# E1: sem os pareceres aprovados no head` já estava na linha da criação. O mesmo vale para o `# E19: sem branch` do M49 de lote-l08-e19 (360186e8). M5 fica em `contagens_do_intervalo`, M15 em `registrar_vermelha`, M7 em `relogios_do_cartao`, o M2 de pn4 em `hora_da_aprovacao` e M17 e M20 em `parecer_de_portao_da_branch`. Em todos os oito, a troca do `para` é a mesma de antes, só com mais contexto.
- **`--conferir --todas --rev HEAD`:** sai sem nenhuma linha `o trecho aparece`. Restam só as 1188 linhas `id de mutante repetido`, já descritas no PR.
- **Equivalência do M2 de hooks-corpus-rapido:** apliquei o mutante à mão. `forge-testes --listar` dá o mesmo plano para `hooks/doutor.py` e `hooks/conformidade.py` (6 e 7 módulos `volta_`, antes e depois), e o teste da spec passa. O mutante é equivalente, mas o motivo escrito aponta o mecanismo errado (A1).
- **Teste novo fora do escopo:** está certo. `ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` já roda `--conferir --todas` na raiz, conta as linhas ` · o trecho aparece ` (0 vezes incluso) e reprova o que estiver fora das pendentes. Com a lista vazia, ele já faz o que o teste do desenho faria. `python3 -m unittest tests.test_forge_mutante.ConferirTodas`: 10 testes OK.
- **Mutantes à mão:** meu `bin/forge-mutante` foi recusado pelo teto da máquina (load1/nproc 1.00, R-TETO). Cito a rodada do autor: 7 mutantes morrem, o M2 é equivalente declarado e o M15 sobrevive, como está nos Riscos do PR.
- **Tamanho:** sem código de produção. O diff toca só specs, fixture e changelog.

## Achados
- A1 (recomendado) tests/mutantes/hooks-corpus-rapido.json:18 · O motivo do `equivalente` cita JUNTO_DO_MODULO, mas o plano de hooks/ não o usa (só modulos_do_teste e modulos_sem_mapa usam). Quem traz os VOLTA_UNICA é o quem_importa, pelo fecho dos que importam test_hooks. Corrigir o texto.
- A2 (recomendado) tests/mutantes/lote-unico-032-l32-2.json:39 · O M15 sobrevive sem declaração: o teste não vê o \x1b cru, que o JSON grava como \u001b. Abrir o cartão que o PR promete, para fortalecer test_o_id_gravado_so_leva_caractere_imprimivel.

## Parecer
Aprovado. As 9 âncoras ficam na ocorrência que a guarda descreve, a lista de pendentes esvazia como a catraca exige e tirar o teste novo evita duplicar o `ConferirTodas`. O M2 é mesmo equivalente. A1 e A2 viram cartão depois do merge.

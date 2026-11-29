---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-o1-espera-pendente
commit: 26a4e01620c8c55eb5433ce0e5c37d399487bc01
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (O1-ESPERA-PENDENTE, E14.161; review E14.191, 1ª rodada)

Gatilhos: guarda da catraca (R-CONFORMIDADE afrouxada: vermelho vira espera), tests/catraca.py.

## Escopo lido
Diff `c6edfe25..26a4e016`: `tests/catraca.py` (2315-2326 e o comentário em 154), `tests/test_catraca.py` (2 testes novos em `EsperaNaoEVermelho`), `tests/mutantes/v048-o1-espera-pendente.json` (O1-M1 a O1-M3), `tests/mutantes/v0481-espera-amarela.json` (M2 e M3 realinhados), fragmento do changelog. Lidos também `arquivo_da_violacao` (1206), `msg_protegido` (1201), `regra_compilados` (1313), `espera` (2341) e o workflow `.github/workflows/catraca.yml` (rc 3 → saída `espera` → check exigido renomeado, pendente).

## Conclusão
O afrouxamento fica no que foi pedido. A espera nova sem a marca no título exige que **todas** as violações sejam `mudança em <arquivo>` (`so_protegido = all(map(arquivo_da_violacao, viol))`, `tests/catraca.py:2319`), e `arquivo_da_violacao` só aceita o texto exato de `msg_protegido` (reconstrói e compara, 1212). Nenhuma outra regra produz esse texto: todas as outras R-CONFORMIDADE têm prefixo fixo diferente de `mudança em`. As travas que já existiam continuam na mesma condição e vêm antes da disjunção: `not custo` (R-CUSTO e falha do git por `NAO_LIBERAVEL`, 2300), `not liberado`, `eventos is not None`, e o PR ou as execuções sem resposta tiram a espera (`falhas`, 2321-2326). A espera não fica verde nem libera o merge: o script roda **da base** (o PR não muda a própria catraca), e o rc 3 só renomeia o agregador para `catraca (espera rótulo)`, de modo que o check exigido `catraca` fica pendente até o rótulo do dono (workflow sem mudança). O rótulo já liberava essas violações antes; só a cor muda (vermelho para amarelo). A marca no título segue com o comportamento anterior.

As violações com o texto de protegido incluem as formas compiladas fora de `PROTEGIDOS` (`regra_compilados`, 1316), que também caem na espera. Isso é coerente: elas já pedem o rótulo como protegido, e a espera continua barrando o merge.

Provas: os testes `test_so_protegido_sem_titulo_e_espera_sai_3` e `test_protegido_e_dono_trocado_sem_titulo_sai_1` passam (as classes `EsperaNaoEVermelho` e `EsperaDoRotuloSoComAApiRespondendo` rodadas localmente: 34 OK). Mutantes rodados no head: O1-M1, O1-M2 e O1-M3 morreram, e M2 e M3 de v0481-espera-amarela morreram. CI do head 26a4e016 (PR #990): suíte 1-5, baterias, instalação e teto verdes; `catraca (espera rótulo)` e `bateria (espera parecer)` mostram a espera, como esperado sem o rótulo e sem os pareceres.

Sondas de abuso, só minhas, sem título com a marca, sobre a lógica de decisão (violações injetadas por mock, o resto real): 8 de 8 deram o esperado. Só protegido: 3. Protegido com R-CUSTO, com falha do git (`NAO_LIBERAVEL`) ou com outra R-CONFORMIDADE: 1. Só protegido sem eventos, com as execuções em `None` ou com o PR sem resposta: 1. Texto de protegido com um caractere a mais: 1. Nenhuma prova bloqueante, por isso o bloco de sondas fica vazio.

## Achados

## Sondas

## Detalhe dos achados
Sem achados. O que observei e não é achado: o comentário do workflow em `.github/workflows/catraca.yml:18` ainda descreve o rc 3 só como "o título declara `[afrouxa-regra`". É doc desatualizada em arquivo protegido; corrigir agora poria mais uma mudança protegida neste PR. Fica para quem tocar o workflow depois.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: só leitura estática, unittest, forge-mutante e gh (leitura do CI). O varredor de segredos e o SAST não estão no PATH: é uma lacuna do ambiente, sem impacto aqui porque o diff não toca segredo nem dependência.

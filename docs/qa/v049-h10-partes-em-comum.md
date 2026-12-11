---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: 6f6badf74e5a9f010d3ed86796d102f582515cba
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 (E1.1591, PR 1401, `partes_com_arquivo_em_comum` do H10)

Head de código 6f6badf7; o head do PR (f5dd1660) só soma o parecer de review. Cópia própria de revisão; o portão de qa faltava (`forge-check pr --previo`: "qa: sem parecer").

- ci: 6f6badf74e5a9f010d3ed86796d102f582515cba verde

Os checks lidos (`gh pr checks 1401`) são do run do f5dd1660, descendente só com o parecer de review: suíte 1/10 a 10/10, `bateria (passos)`, `(pareceres)`, `(verificações longas)`, `(python 3.14)`, instalação, `catraca (conferência)` e teto de pulados verdes; pendente só `bateria (espera parecer)`. Suíte inteira não rerrodada.

## Critério → teste → resultado
Obrigação: H10-ENTREGA-GRANDE-EM-PARTES (v049 E1.1545) e as guardas do brief (AR-1, AR-2).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| arquivo em comum recusa | `test_arquivo_em_comum_entre_duas_partes_recusa`, `test_separadores_e_aspas_da_linha_valem` | par de partes, `./` do começo, aspas | passa; vermelho na base |
| glob ou pasta recusa | `test_glob_ou_pasta_recusa_sem_comparar` (`*`, `?`, `[`, `pasta/`, `./`) | cada marca de glob | passa; vermelho |
| `./` vazio vira pasta | `test_raiz_em_duas_partes_recusa_como_pasta` | item que o `./` esvazia | passa; M1, M7, M8 morrem |
| parte sem arquivo | `test_parte_sem_arquivo_recusa` | vazio e só separador | passa; M2 morre |
| 4 a 6 partes, fora só avisa | `test_fora_de_4_a_6_partes_so_avisa` | 1, 3, 4, 6, 7 | passa; M5 morre |
| nome com controle | `test_nome_com_controle_sai_trocado` | `\x1b` | passa |
| item com `..`, absoluto ou outra grafia do mesmo arquivo | nenhum | `..`, `/abs`, `//`, `/./` | sem teste e sem guarda: ver A1 |

## Evidência
- `python3 -m unittest tests.test_forge_tamanho`: `Ran 64 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_forge_tamanho`: `vermelho: base=34899e71ef38 head=f5dd1660eb04`; os 8 testes de `PartesEmComum` saem `H=ok · B=erro · prova (API ausente)`; `contagem: não prova (passa na base)=56; prova (API ausente)=8`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-h10-partes-em-comum.json` recusou por carga (`semáforo da máquina saiu 3`, load1/nproc 1.00 no teto 0.75; nada executado). À mão, numa cópia descartável do 6f6badf7, cada `de`->`para` da spec sozinho contra `tests.test_forge_tamanho.PartesEmComum`: M1 a M8 morreram, todos por `FAILED (failures=n)`. Não vale como a saída da ferramenta; a rodada oficial fica pendente da carga baixar.
- Janela de carga: `/proc/loadavg` 5.02 no início do bloco de mutação (do nó, não vale); sem `cpu.pressure` no cgroup, `cpu.stat` lido sem throttled.
- Sondas de abuso (`python3 -I`, partes P1 a P4 sem comum, P5 e P6 com o par abaixo): `./` com `./`, vazio, `..`, `.`, `../`, `pasta/` são recusados. Passam como "sem arquivo em comum": `../x.py` com `x.py`; `/abs/p.py` com `p.py`; `bin/../bin/p1.py`, `bin//p1.py`, `bin/./p1.py`, `././bin/p1.py` com `bin/p1.py` (P1 é o mesmo arquivo e o par com P1 não sai).

## Achados
- A1 (bloqueante) bin/forge_tamanho.py:197 · só o `./` do começo é tirado: `bin/../bin/p1.py`, `bin//p1.py`, `../x.py` e `/abs/p.py` passam como sem arquivo em comum com `bin/p1.py`, `x.py`, `p.py`. Falha aberta, sem teste. Recuse `..` e absoluto (falha fechada) ou normalize, com teste que caia sem a guarda.

## Parecer
Reprovado por A1 (bug médio: entrada adversa, e a função ainda não tem chamador). As guardas declaradas (AR-1, AR-2: `./`, vazio, glob, pasta, faixa de partes) têm teste de comportamento que cai sem elas. Volta ao autor; na revalidação, `forge-check parecer delta`.

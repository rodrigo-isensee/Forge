---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: eee76c80c52c5421fb3c2e385d308ffa3f503769
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 (E1.1591, PR 1401, `partes_com_arquivo_em_comum` do H10), revalidação no eee76c80

1.ª rodada no 6f6badf7 (reprovado por A1). Esta rodada testa o delta 6f6badf7..eee76c80 (`bin/forge_tamanho.py`, `tests/test_forge_tamanho.py`, specs de mutantes), listado por `forge-check parecer delta`.

- ci: eee76c80c52c5421fb3c2e385d308ffa3f503769 verde

`gh pr checks 1401` no eee76c80: suíte 1/10 a 10/10, `teto de pulados`, `bateria (passos)`, `(pareceres)`, `(verificações longas)`, `(python 3.14)`, `(suíte verde, falta parecer)`, instalação, `catraca (conferência)` e `(conferência verde, falta rótulo)` verdes; pendente só `catraca (espera rótulo)` (espera o rótulo do dono, por desenho). Suíte inteira não rerrodada.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| arquivo em comum recusa | `test_arquivo_em_comum_entre_duas_partes_recusa`, `test_separadores_e_aspas_da_linha_valem` | par de partes, `./`, aspas | passa; vermelho na base |
| glob ou pasta recusa | `test_glob_ou_pasta_recusa_sem_comparar` | cada marca de glob, `pasta/`, `./` | passa |
| `./` vazio vira pasta | `test_raiz_em_duas_partes_recusa_como_pasta` | item esvaziado pelo `./` | passa; mutantes morrem |
| parte sem arquivo | `test_parte_sem_arquivo_recusa` | vazio, só separador | passa |
| 4 a 6 partes, fora só avisa | `test_fora_de_4_a_6_partes_so_avisa` | 1, 3, 4, 6, 7 | passa |
| nome com controle | `test_nome_com_controle_sai_trocado` | `\x1b` | passa |
| `..`, absoluto e outras grafias do mesmo arquivo (A1) | testes novos do delta (absoluto, `..`, `//`, `./` no meio, NFD) | `/x`, `a/../b`, `..`, `./../x`, `a/b/`, `a//b`, `a/./b`, NFD=NFC | passa; A1 fechado |

## Evidência
- `python3 -m unittest tests.test_forge_tamanho` no eee76c80: `Ran 67 tests ... OK`.
- Vermelho antes do verde: na 1.ª rodada, `bin/forge-testes --vermelho origin/develop --modulos test_forge_tamanho`: `vermelho: base=34899e71ef38`, os 8 testes de `PartesEmComum` `prova (API ausente)`. Os testes do delta (A1) caem sem a guarda, pelos mutantes M9 a M12 abaixo.
- Mutantes: `bin/forge-mutante` recusou por semáforo e carga (nada executado); não vale como a saída da ferramenta. À mão, em cópia do TMPDIR do eee76c80, M1 a M8 (spec 1) e M9 a M12 (`tests/mutantes/v049-h10-partes-em-comum-2.json`, um por operando da `chave_do_item`) morreram todos, controle verde. A rodada oficial segue pendente da carga baixar.
- Sondas (`python3 -I`, quatro partes sem comum e a quinta com o item): `./`, vazio, `..`, `./.`, `../x.py`, `/abs/p.py`, `bin/../bin/p1.py` recusados como falha fechada; `bin//p1.py`, `bin/./p1.py`, `./bin/p1.py` viram a chave de `bin/p1.py` e acusam o comum. Nenhum passa como "sem arquivo em comum".
- Janela de carga: sem `cpu.pressure` no cgroup; `/proc/loadavg` é do nó e não vale; o veredito não depende de tempo.

## Parecer
Aprovado: A1 fechado no eee76c80; as guardas (AR-1, AR-2) têm teste de comportamento que cai sem elas; nenhum item `./`, vazio, com `..` ou absoluto passa como sem arquivo em comum. A função segue sem chamador; a pasta sem barra e a caixa dependem da árvore e ficam com o chamador do PR-3 (A2 da segurança).

---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-autores
commit: c4d94a052e1f9e44cd839f024e504d89056eb718
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 a cópia de quem está em `autores` fica no varrer --entregues (PR 1645, P5a, M14)

- ci: c4d94a052e1f9e44cd839f024e504d89056eb718 verde
`gh pr checks 1645` no head c4d94a05: suíte 3.12 partes 1 a 10, mutação das duas specs do diff, instalação 3.14, teto de pulados, catraca, conferência e verificações longas: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

## Achados
- A1 (bloqueante) bin/forge-copia:1052 · Sobrevive a retirada de `math.isfinite(a["desde"])`: `desde: NaN` (o json do Python aceita) passa a valer, `agora - NaN < prazo` é falso e a cópia do autor sai. O teste de forma só tem `desde` string; falta o caso NaN/inf.
- A2 (bloqueante) bin/forge-copia:1053 · Sobrevive a retirada de `all(isinstance(b, str) ...)` sobre `escrita`: com `escrita: ["melhoria/x", 1]` o registro vale e o forge-copia segura só pela parte boa, em vez de segurar toda cópia. O teste de forma só tem `escrita` string solta; falta lista com elemento não string.

## Critério → teste → resultado
Sem especificação de UX. Obrigações: M14 do A14 (corte P5a) do COPIA-APAGA-AO-ENVIAR e H2-AUTOR-FICA-ATE-O-MERGE.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Autor no prazo e sem lápide segura a cópia | `Autores.test_a_autor_no_prazo_sem_lapide_segura` | prazo e lápide | passou; vermelho na base (asserção) |
| Lápide do autor solta a cópia | `Autores.test_b_autor_com_lapide_sai` | lápide | passou; mata a inversão da condição da lápide |
| Autor fora do prazo solta a cópia | `Autores.test_c_autor_fora_do_prazo_sai` | prazo (200 h contra 2 h) | passou; mata a retirada do prazo |
| `autores` fora da forma segura toda cópia (ilegível, objeto, objeto vazio, lista no lugar do objeto, id inválido, `desde` string, `escrita` string) | `Autores.test_d_autores_fora_da_forma_segura` | vazio, tipo errado | passou; vermelho na base; incompleto: NaN e elemento não string de `escrita` não estão (A1, A2) |
| Autor de outra branch não segura | `Autores.test_e_autor_de_outra_branch_nao_segura` | outra branch | passou |
| Sem `autores` no arquivo, a cópia sai | `Autores.test_sem_autores_sai` | ausente | passou |
| A releitura antes do rename também lê `autores` (A9) | `Autores.test_autor_gravado_depois_da_primeira_leitura_segura` | autor gravado depois da 1.ª leitura | passou; vermelho na base (exceção) |
| O varrer do fechar (sem --entregues) não lê `autores` | `Autores.test_f_varrer_sem_entregues_nao_le_autores` | escopo do corte | passou; vermelho na base |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 477548e93f4a9d0f53cf3dabe0601f1dac579726 --modulos test_forge_copia_varrer`): `vermelho: base=477548e93f4a head=c4d94a052e1f`; prova (asserção) em `test_a`, `test_d` e `test_f`, prova (exceção) em `test_autor_gravado_depois_da_primeira_leitura_segura`; contagem: não prova (passa na base)=89; prova (asserção)=3; prova (exceção)=1. `test_b`, `test_c`, `test_e` e `test_sem_autores_sai` passam na base: guardam o que o corte não pode afrouxar e são o que mata as trocas de lápide e prazo.
- Mutantes declarados (`bin/forge-mutante` nas duas specs do diff, `rev=c4d94a052e1f`): as sete trocas morreram (`bin/forge-copia:1036`, `:1046`, `:1051`, `:1055` duas vezes, `:1301`, `:1363`). Cobertura (`--cobertura --base 477548e9`): `coberta` nas quatro linhas de guarda mudadas em `retomaveis` e `branches_vigentes`.
- Mutantes que o QA somou, numa spec fora da árvore, contra os mesmos testes: retirar `math.isfinite` (`bin/forge-copia:1052`): sobreviveu; retirar `all(isinstance(b, str) ...)` (`:1053`): sobreviveu; retirar o formato do id (`:1051`): morreu; retirar `isinstance(a, dict)` (`:1051`): sobreviveu, equivalente (o `.get` de um item lista levanta e o `except` segura toda cópia). Dois sobreviventes reais viram os achados A1 e A2.
- Janela de carga: `cpu.pressure` não existe (PSI desligado); a primeira rodada de mutantes foi recusada por carga alta (load1/nproc 1.00) e a repetição, com a máquina livre (0.00), rodou; só o módulo afetado e os mutantes rodaram, a suíte foi lida do CI.
- Acessibilidade e E2E de navegador: não se aplicam (sem tela).

## O que volta ao autor
Dois casos no `test_d` (ou subTests novos): `desde` NaN (e infinito) e `escrita` com elemento não string, cada um com a cópia ficando; os dois sobreviventes acima devem morrer. Teste novo vai em commit próprio do autor.

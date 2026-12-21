---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-autores
commit: 0872fe0cadf4b5e64c4f32b8b42ecff45382ee50
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 a cópia de quem está em `autores` fica no varrer --entregues (PR 1645, P5a, M14)

- ci: 0872fe0cadf4b5e64c4f32b8b42ecff45382ee50 verde
`gh pr checks 1645` no head 0872fe0: suíte 3.12 partes 1 a 10, mutação das duas specs do diff, instalação 3.14, teto de pulados, catraca, conferência e verificações longas: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

## Revalidação (delta c4d94a0..0872fe0: `tests/test_forge_copia_varrer.py` e `tests/mutantes/v049-copia-apaga-autores.json`)
- A1 (resolvido): `test_d` ganhou `desde` NaN e `desde` -inf. O mutante de `bin/forge-copia:1052` (retirar `math.isfinite`, `bin/forge-copia:1052`) morreu no CI do head (job `mutação (specs do diff)`, run 50907351370, `rev=0872fe0`).
- A2 (resolvido): `test_d` ganhou `escrita: ["melhoria/outra", 1]`. O mutante de `:1053` (retirar `all(isinstance(b, str) ...)`, `:1053`) morreu no mesmo job.
- `desde` +inf fora do teste é aceitável: `agora - inf` dá -inf, menor que o prazo, e o registro segura a cópia, que é o lado seguro. A retirada de `isfinite` só muda o resultado para NaN e -inf, que estão cobertos.
- Mutação local não rodou: `forge-mutante --base c4d94a05` recusou por carga (load1/nproc 1.00, teto 0.75) e não executou nada; vale a evidência do CI do mesmo sha.
- Janela de carga: `cpu.pressure` indisponível; a única tentativa local foi recusada pela carga.
- O código de produção não mudou no delta; os demais itens do parecer anterior seguem.

## Critério → teste → resultado
Sem especificação de UX. Obrigações: M14 do A14 (corte P5a) do COPIA-APAGA-AO-ENVIAR e H2-AUTOR-FICA-ATE-O-MERGE.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Autor no prazo e sem lápide segura a cópia | `Autores.test_a_autor_no_prazo_sem_lapide_segura` | prazo e lápide | passou; vermelho na base |
| Lápide do autor solta a cópia | `Autores.test_b_autor_com_lapide_sai` | lápide | passou |
| Autor fora do prazo solta a cópia | `Autores.test_c_autor_fora_do_prazo_sai` | prazo | passou |
| `autores` fora da forma segura toda cópia (inclui NaN, -inf e `escrita` com item não string) | `Autores.test_d_autores_fora_da_forma_segura` | vazio, tipo errado, não finito | passou; os dois mutantes novos morrem |
| Autor de outra branch não segura | `Autores.test_e_autor_de_outra_branch_nao_segura` | outra branch | passou |
| Sem `autores`, a cópia sai | `Autores.test_sem_autores_sai` | ausente | passou |
| Releitura antes do rename lê `autores` (A9) | `Autores.test_autor_gravado_depois_da_primeira_leitura_segura` | gravado depois da 1.ª leitura | passou |
| Varrer do fechar não lê `autores` | `Autores.test_f_varrer_sem_entregues_nao_le_autores` | escopo do corte | passou |

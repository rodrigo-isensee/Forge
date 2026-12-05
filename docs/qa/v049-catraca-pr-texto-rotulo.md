---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-pr-texto-rotulo
commit: 6b1f172bb68cb96f741455782f82a8d9c7dbbee2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 catraca pr-texto cruza `Rótulo: sem afrouxamento` com os arquivos protegidos, revalidação da volta 1 (E1.608, PR 1263)

- ci: 6b1f172bb68cb96f741455782f82a8d9c7dbbee2 verde via 22820c86805720ee5bb38c498015fdc650ded009

`gh pr checks 1263` no head 22820c86 (descendente do Revisar-sha; o diff `6b1f172b..22820c86` é só `docs/reviews/v049-catraca-pr-texto-rotulo.md`): suíte 1/10 a 10/10, passos, pareceres, python 3.14, verificações longas, instalação, teto de pulados, árvore provada, `catraca (conferência)` e `catraca (conferência verde, falta rótulo)` verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono. Sem suíte completa e sem mutação nesta máquina (a mutação é do CI; specs `tests/mutantes/v049-catraca-pr-texto-rotulo.json` e `-2.json`).

## O que mudou (`forge-check parecer delta`, 1d0e1b1e..6b1f172b)
`tests/catraca.py` (`violacoes_do_rotulo_declarado`: a linha do modelo `real (catraca)` sai do vermelho; corpo em NFKC, sem invisível, marcação no início aceita), `tests/test_catraca.py`, as duas specs de mutantes e o fragmento do changelog.

## Achados da rodada anterior
- A1 fechou: a linha do modelo `Rótulo: sem afrouxamento real (catraca)` sem rótulo devolve `[]` (espera do passo de regras, rc 3 amarelo); só a declaração sem o qualificador reprova, defeito de texto. Provado pelo subteste `(self.MODELO, (), 0)` do ataque em modo `pr-texto` e por `test_linha_do_modelo_sem_rotulo_fica_com_a_espera`.
- A2 fechou: `catraca (conferência)` está verde no CI do head, então a entrega e a linha `- ci:` não dependem mais do rótulo; ficam pendentes só as esperas já previstas.

## Vermelho antes do verde
Sem `forge-testes --vermelho` (módulo `test_catraca` inteiro, fora do pedido de só afetados); feito à mão numa cópia fora da árvore: testes do HEAD com `tests/catraca.py` de 1d0e1b1e. Saída: `Ran 11 tests ... FAILED (failures=9)`: `test_grafia_que_a_tela_mostra_igual_conta` (6 subtestes: lista, negrito, citação, acento decomposto, invisível, dois-pontos largos), `test_linha_do_modelo_sem_rotulo_fica_com_a_espera` (2 subtestes) e `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo` (linha do modelo, sem rótulo). No HEAD: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_catraca.RotuloDeclaradoNoTextoDoPr` dá `Ran 11 tests ... OK`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Declaração sem o qualificador + protegido + sem rótulo barra | `test_catraca_yml_com_a_linha_e_sem_rotulo_barra` | arquivo protegido | passou |
| Ataque no pr-texto: cai sem rótulo, passa com ele; linha do modelo fica em rc 0 | `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo` | rótulo presente x ausente; modelo x declaração | passou |
| Vermelho só por defeito: linha do modelo fica com a espera | `test_linha_do_modelo_sem_rotulo_fica_com_a_espera` | `real (catraca)` em marcação, caixa, sem espaço | passou |
| Grafias que a tela mostra igual não escapam | `test_grafia_que_a_tela_mostra_igual_conta` | NFKC, invisível, marcação | passou |
| Só o nome exato `afrouxa-regra` vale; sem protegido, dia a dia, fora do Actions, evento ilegível, comentário | testes anteriores da classe | nome logo fora do limite, JSON inválido, comentário multilinha | passou |

Cobertura das linhas mudadas: a regex com o `(?!...)`, o NFKC, a remoção de invisíveis e o prefixo de marcação têm teste próprio e mutante declarado (RD-M9 a RD-M13, mais o RD-M4 reescrito); sem linha de guarda descoberta. A declaração `Rótulo: sem afrouxamento real` (sem `(catraca)`) segue reprovando, como o teste de grafias prevê.

## Parecer
Aprovado. A1 e A2 fecharam e o delta não trouxe defeito novo.

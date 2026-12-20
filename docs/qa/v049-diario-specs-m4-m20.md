---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-specs-m4-m20
commit: 310b87b09fe5e1dd48fc3d523364d2f1f84ec035
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 (E1.2942), PR 1598, primeira rodada no head 310b87b0

Diff do PR contra a `develop`: duas linhas de spec em `tests/mutantes/` e um fragmento em `changelog.d/`, sem código de produção. Sem especificação de UX nem contrato de API; as obrigações são as duas guardas que as specs declaram.

afrouxamento real: não

- ci: 310b87b09fe5e1dd48fc3d523364d2f1f84ec035 verde
`gh pr checks 1598` no head: suíte 10/10, `mutação (specs do diff)` das duas specs, `mutação (lista das specs)`, instalação, catraca, teto de pulados e bateria (passos, verificações longas) em `pass`. Só `bateria (espera parecer)` está pendente, e é o que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Guarda `medida/release` (a release atual é o merge que nenhuma tag v* contém), spec `d12-medida-e3b` | `tests.test_voltas.MedidaDaRelease.test_a_piora_da_026_para_a_028_avisa_com_os_numeros_e_a_fonte_e_sai_0` contra o trecho `if not dentro:` de `bin/forge_medidas.py:94` | commit sem tag que o contenha | passou; mutante morre |
| Guarda "arquivo livre não conta como junto", spec `lote-l08-e16`, `bin/forge-check:2330` | `tests.test_qa_lote_l08.QaE16TesteEParecer.test_parecer_citando_o_commit_anterior_ao_teste_e_recusado_mesmo_em_commit_separado` | commit só com arquivo livre (o parecer) | passou; mutante morre |
| Spec bem formada e lista conferida | `tests.test_forge_mutante.ConferirTodas` | `n/a` | 12 testes, OK |

## Cenários e resultado real
- **Mutantes pela via oficial:** `bin/forge-mutante tests/mutantes/d12-medida-e3b.json tests/mutantes/lote-l08-e16.json` recusou: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Não contornei o semáforo. O CI do mesmo head rodou as duas specs (`mutação (specs do diff)`, `pass`) e o review cita `morreu` para `bin/forge_medidas.py:94` e `bin/forge-check:2330`.
- **Mutação conferida à mão (complemento, não substitui o CI):** cópia descartável em `$TMPDIR` do head, uma troca por vez, exatamente o `de`/`para` das specs (cada `de` aparece uma vez no arquivo alvo). M4 (`if not dentro:` por `if False:`): o teste declarado falha (`FAILED (failures=1)`); no head limpo, `OK`. M20 (retirada do filtro `livre(...)`): o teste declarado falha (`FAILED (failures=1)`); no head limpo, `OK`. Os dois mutantes morrem com o controle verde.
- **Vermelho antes do verde:** não se aplica a código novo (só alvo de spec trocado); a falha sob mutante acima faz o papel. A spec antiga de M4 mirava `bin/forge-check`, onde `if not dentro:` só existe em outra guarda (`parecer delta`), e a de M20 citava um método que não existe mais (conferido pelo review); as duas trocas corrigem alvo quebrado.
- **Afrouxamento:** nenhum. Nenhuma guarda sai da lista, cada spec segue com um teste que mata o mutante, `tests/config.json` intocado.
- **Janela de carga:** mutação local indisponível por carga (acima); sem rodada de E2E nem de velocidade, então a janela de cgroup não se aplica.
- **Teste de banco ou navegador:** nenhum envolvido.
- **Prova do oráculo:** sem oráculo; o pedido não é de guarda nova.

## Evidência
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas` no head: `Ran 12 tests in 12.554s`, `OK`.

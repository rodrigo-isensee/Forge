---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-suite-diz-o-que-travou
commit: 04c7de42fc4922d8f75915a313741676e7c9b227
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 3
data: 2026-12-25
---
# QA: v052 E900.210 (PR 1763)

- ci: 04c7de42fc4922d8f75915a313741676e7c9b227 verde

Aprovado. Um teste preso deixa a parte vermelha, com o nome na tela e sem processo vivo depois. Os quatro achados são recomendados e viram cartão.

Afrouxamento real: não. Na comparação com a develop entra um limite que só reprova; completude, conferência da árvore, teto de pulados e veredito seguem, e fora do Actions não há prazo.

## Achados

- A1 (recomendado) scripts/suite-partes.py:422 · Com prazo, a parte adota órfãos e não os colhe: o órfão morto fica zumbi e `kill 0` ainda responde. Teste de brinquedo que espera a morte dele passa na develop e reprova no head.
- A2 (recomendado) scripts/suite-partes.py:138 · O método travado só aparece no fim do registro, limitado a 4000 bytes; a anotação traz só a unidade. Teste que escreve 5000 bytes antes de travar some da tela. A mensagem não diz o que fazer.
- A3 (recomendado) scripts/suite-partes.py:487 · O prazo não cobre a descoberta no processo pai: módulo de teste que trava no import deixa a parte presa até o corte do job, sem nome, como antes.
- A4 (recomendado) scripts/suite-partes.py:436 · No resumo do passo, o estouro sai como `falhou sem teste identificado` e `FAILED (prazo)`; a unidade em curso não chega ao resumo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste preso: parte vermelha, unidade nomeada | `PrazoDaParte`, filho preso; sonda `preso` | prazo esgotado | passou |
| Método do teste preso na tela | sondas `preso` e `falador` | registro acima de 4000 bytes | passou no caso comum; falha na fronteira (A2) |
| Nenhum processo vivo depois | `PrazoDaParte`, neto e órfão; sonda `preso` | sessão própria | passou |
| Parte no prazo sai como antes, com pulados e tempos | `PrazoDaParte`, parte no prazo; anotações do CI | fora do Actions | passou (ver A1) |
| Cabe no job e só leva nome seguro | `PrazoDaParte`, prazo e texto | nenhuma unidade em curso | passou |
| Cada guarda com mutante | `tests/mutantes/v052-suite-diz-o-que-travou.json` e `-2.json` | n/a | passou |

## Cenários e resultado real
Sondas em repositório de brinquedo no rascunho, com o prazo baixado só nelas.

- **`preso` (prazo de 10 s):** código 1 em 10,4 s, sem pulados gravados. A tela mostrou `test_a (test_a.T.test_a) ...` no fim do registro, `::error ... em curso: test_a há 10 s` e `FAILED (prazo)`. Nenhum processo com a marca da sonda nem do brinquedo ficou vivo.
- **`falador`:** o mesmo vermelho, mas o nome do método não saiu; ficou só a unidade `test_a`.
- **`orfao` (prazo de 600 s, sob Actions):** com o script da develop, código 0; com o do head, código 1 (`orfao morto ainda responde ao kill 0`). Nenhum teste real foi visto caindo por isso: as 10 partes do CI passaram, e `tests.test_jarvis_soltar` e o teste de prazo de `tests.test_oraculo_sempre_atual` passaram aqui sob um pai que adota órfãos.
- **`import`:** com `time.sleep` no import do módulo, nenhuma saída em 120 s apesar do prazo de 10 s.
- **Leitura do código, sem sonda:** `esperar` chama o vigia uma vez depois que todos saíram; parte que acaba no limite sai `FAILED (prazo)` com `nenhuma unidade`. A janela é estreita e a parte já passou do prazo.
- **Parte normal no CI:** as anotações `forge-tempos` das partes 1 e 2 e o teto de pulados estão no head.

## Testes, vermelho e mutantes
- `python3 -m unittest tests.test_suite_partes`: 68 testes, OK.
- `bin/forge-testes --vermelho 6f4aec9951e982d312a8a2ec26bcead26eb21f50 --modulos test_suite_partes` (head da cópia: o de código mais um commit de parecer):

```
tests.test_suite_partes.PrazoDaParte.test_filho_preso_sai_vermelho_com_a_unidade_e_sem_netos_vivos · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_prazo_cabe_no_job_e_o_texto_so_leva_nome_seguro · H=ok · B=erro · prova (API ausente)
tests.test_suite_partes.PrazoDaParte.test_parte_no_prazo_sai_como_hoje_com_pulados_e_tempos · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=65; prova (API ausente)=1; prova (asserção)=2
```

- Mutantes: 15 declarados em duas specs. `bin/forge-mutante --cobertura --base 6f4aec9951e982d312a8a2ec26bcead26eb21f50` marca como `coberta` as 8 linhas de condição que lista (74, 78, 91, 105, 128, 129, 421 e 504 de `scripts/suite-partes.py`), e a leitura do diff não achou guarda sem mutante. A rodada foi lida no CI: os dois jobs `mutação (specs do diff)` concluíram com sucesso no head.

## CI
No head de código, suíte nas 10 partes, teto de pulados, python 3.14, instalação, mutação e catraca (conferência) concluídos com sucesso. As falhas de catraca são de rodada anterior à verde.

## Não cumprido
`forge-check pr --previo`: não cumprido, por ordem.

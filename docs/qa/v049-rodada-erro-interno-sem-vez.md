---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-rodada-erro-interno-sem-vez
commit: 1ce318e82b7e7988944d1237d30e9b2aa1ef34db
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (erro interno no `--rodada` do pesado sai sem a vez, PR 1706)

Etapa E1.3724, sobre a entrega da E1.3553. Base 5b9de9bec049b4c2dbe1da91ad17ba3533bfb911. Depois do `commit:` só entraram pareceres.

Reprovado por um furo de prova, não por defeito do código: a linha que define o que conta como erro interno ficou sem mutante, e um estreitamento dela passa pelos testes. O comportamento entregue confere em tudo o que foi exercitado.

- ci: 1ce318e82b7e7988944d1237d30e9b2aa1ef34db verde
`check-runs` do sha (run 51524567864): todos `success` ou `skipped`, com as 10 partes da suíte, a instalação, a catraca e a mutação das duas specs do diff.

## Achados
- A1 (bloqueante) hooks/pesado.py:592 · O `except Exception` do `principal_da_rodada` é guarda nova sem mutante. Trocado por `(ValueError, OSError)`, os 6 testes passam, e outro erro voltaria ao `executar`, que sai 0. Falta teste com erro de outra classe (ex.: `KeyError`) e o mutante na spec (`R-QA`).

## Os ataques do corpo caem no código anterior e passam agora?
Sim nos quatro que descrevem o defeito. O quinto (hook comum segue liberando) já passava, como o corpo declara: protege o que não pode mudar.

`bin/forge-testes --vermelho 5b9de9bec049b4c2dbe1da91ad17ba3533bfb911 --modulos test_hooks_pesado`, saída 0:

```
vermelho: base=5b9de9bec049 head=7d45638a1a4b módulos=test_hooks_pesado (restrito por --modulos)
revertidos à base: changelog.d/v049-rodada-erro-interno-sem-vez.md, docs/reviews/v049-rodada-erro-interno-sem-vez.md, hooks/pesado.py
mantidos no HEAD: tests/mutantes/v048-remover-trava-pesado.json, tests/mutantes/v049-rodada-erro-interno-sem-vez.json, tests/test_hooks_pesado.py
ErroInternoNaRodada.test_aviso_que_nao_grava_nao_devolve_o_erro_ao_executar · H=ok · B=falha · prova (asserção)
ErroInternoNaRodada.test_contrato_sem_uma_saida_falha_antes_de_pedir_a_vez · H=ok · B=falha · prova (asserção)
ErroInternoNaRodada.test_erro_no_meio_da_rodada_sai_sem_vez · H=ok · B=falha · prova (asserção)
ErroInternoNaRodada.test_o_cliente_le_o_erro_como_sem_vez · H=ok · B=falha · prova (asserção)
ErroInternoNaRodada.test_controle_sem_erro_a_rodada_pega_a_vez · H=ok · B=ok · não prova (passa na base)
ErroInternoNaRodada.test_o_hook_comum_com_o_mesmo_erro_segue_liberando · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=19; prova (asserção)=4
```

(Nomes sem o prefixo `tests.test_hooks_pesado.`; as demais 17 linhas, de classes que o PR não toca, são "não prova".) No head, `python3 -m unittest -v tests.test_hooks_pesado.ErroInternoNaRodada`: `Ran 6 tests`, `OK`.

## Os mutantes declarados morrem no CI deste head?
Sim. Li o log dos dois jobs do run 51524567864, com `base=5b9de9bec049b4c2dbe1da91ad17ba3533bfb911`:

- `tests/mutantes/v049-rodada-erro-interno-sem-vez.json`: 8 de 8 `morreu`, nas linhas 581, 582, 593, 597, 599 e 612 de `hooks/pesado.py`.
- `tests/mutantes/v048-remover-trava-pesado.json`: 3 de 3 `morreu`, nas linhas 530, 551 e 612.

Não rodei as specs de novo. `bin/forge-mutante --cobertura` e `--conferir`, com a mesma base: as condições das linhas 581, 582 e 612 têm mutante, e o trecho de cada spec do diff está no lugar. A cobertura só lê condição Python, por isso não acusa a linha 592.

Mutantes meus sobre a linha 592, em cópia descartável, contra `ErroInternoNaRodada`:

| `except Exception` trocado por | Resultado |
|---|---|
| `ValueError` | morreu |
| `(ValueError, RuntimeError)` | morreu |
| `(ValueError, OSError)` | **sobreviveu** |

Os dois erros que os testes montam são de formato (`JSONDecodeError`) e de sistema. O mutante da linha 612 tira o invólucro inteiro e o da linha 597 cobre o `except` de dentro; nenhum prende a largura do de fora.

## Há afrouxamento real?
Não. O `--rodada` só fica mais restrito, o hook comum segue liberando no erro interno (ADR 0003, com teste) e `hooks/_comum.py` não muda. Na spec da v048, os ids ganharam prefixo e um trecho acompanha a linha que mudou; guardas e testes são os mesmos.

## Obrigação → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Erro interno no `--rodada` não sai 0 | `test_erro_no_meio_da_rodada_sai_sem_vez` | erro antes da vez | passou; largura do `except` sem prova (A1) |
| O cliente lê "sem_vez" | `test_o_cliente_le_o_erro_como_sem_vez` | dois clientes | passou |
| Aviso que não grava não libera | `test_aviso_que_nao_grava_nao_devolve_o_erro_ao_executar` | stderr cheio | passou |
| Contrato incompleto falha antes da vez | `test_contrato_sem_uma_saida_falha_antes_de_pedir_a_vez` | cada uma das três saídas | passou |
| Hook comum segue liberando | `test_o_hook_comum_com_o_mesmo_erro_segue_liberando` | fora do `--rodada` | passou |

## Sondas fora dos testes do autor
Hook real em subprocesso, na pasta de brinquedo dos testes; todas saíram 4:

| Cenário | Obtido |
|---|---|
| `erros.log` é uma pasta | 4, com a linha `R-TETO`; a causa não é gravada |
| `.forge/run` é um arquivo | 4, com a linha `R-TETO`; a causa não é gravada |
| `pesado.json` da máquina é uma pasta | 4, causa no `erros.log` |
| `pesado.json` do projeto é uma pasta | 4, causa no `erros.log` |
| stderr fechado, trava ilegível | 4, causa no `erros.log` |

No terceiro cenário a trava do projeto já estava gravada quando o erro veio, e fica registrada com o pid da sessão. Na base o mesmo resto ficava, com a saída 0; não é regressão.

O recomendado do parecer de segurança sobre o registro do erro sem vigia (linha 593) está lá e não repito aqui.

## O que falta para aprovar
Um teste que monte no `--rodada` um erro que não seja `ValueError` nem `OSError` e o mutante correspondente na spec do pedido. O código de produção não precisa mudar. Acessibilidade e E2E de tela não se aplicam.

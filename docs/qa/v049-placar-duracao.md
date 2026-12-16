---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-placar-duracao
commit: 9a42eae638636fa70317c0cc2cc2d2aa75ae532b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (PR 1499, duração por spec no placar de mutação, E1.2246)

1ª rodada, head 9a42eae6 (junção com a develop sobre c5e50b06 e fab9a801). Escopo: o diff contra a develop 64ae2cb5: `scripts/placar-mutacao.py` (cronômetro `time.monotonic()`, `segundos()` com `math.ceil`, linhas `duracao:` no stderr), `tests/test_placar_duracao.py` (8 testes), a spec `tests/mutantes/v049-placar-duracao.json` (6 mutantes), a linha do mapa em `bin/forge-testes`, os dois ajustes de `tests/test_testes_tocados.py` e o fragmento do changelog. Sem especificação de UX nem API: as obrigações são as do pedido (E1.2246) e os ataques numerados no teste.

- ci: 9a42eae638636fa70317c0cc2cc2d2aa75ae532b verde

CI do `commit:` lido em `gh pr checks 1499` (run 49534908305, mesmo sha): as 10 partes da suíte, instalação, passos, pareceres, verificações longas, teto de pulados, árvore já provada, mutação (lista e specs do diff) e catraca (conferência), todos pass. Só `bateria (espera parecer)` está pendente, e ela espera este parecer. A suíte não foi rerrodada aqui (R-QA).

## Achados
- A1 (recomendado) bin/forge-testes:236 · o mapa liga `test_placar_duracao` a `bin/forge-mutante`, não a `scripts/placar-mutacao.py`, que é o arquivo que o teste exercita; mudança só no script não o escolhe no envio local (o CI roda tudo).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| duração por spec e total no stderr, arredondada para cima | `test_duracao_por_spec_e_total_no_stderr`, `test_fracao_arredonda_para_cima` | 0,3 s vira 1 s; total é ceil da soma (0,6 vira 1) | passou; cai na base |
| relógio que anda para trás dá 0, nunca negativo | `test_relogio_para_tras_da_zero` | duração negativa | passou; cai na base |
| stdout e rc iguais aos de antes | `test_stdout_igual_ao_de_antes` | saída exata, rc 0 com falha | passou; guarda de regressão (passa na base, de propósito); o mutante M5 a mata |
| spec recusada sem rodar leva ` recusada` | `test_recusada_ganha_a_linha_marcada` | rc 2 | passou; cai na base |
| falha (rc 1) não leva a marca | `test_falha_tem_a_linha_sem_marca` | rc 1 contra rc 2 | passou; cai na base |
| stderr só com spec aceita e inteiros (sem injeção) | `test_stderr_so_traz_spec_aceita_e_inteiros` | nome com quebra de linha, eco de `duracao:` do filho | passou; cai na base |
| `--desde` inválido e aviso sem linha espúria | `test_desde_invalido_e_aviso_sem_duracao_espuria` | rc 2, sem Traceback | passou; cai na base |

## Vermelho antes do verde
Rodado por mim: `bin/forge-testes --vermelho 64ae2cb5 --modulos test_placar_duracao`
```
vermelho: base=64ae2cb5efb6 head=9a42eae63863 módulos=test_placar_duracao (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-placar-duracao.md, scripts/placar-mutacao.py
mantidos no HEAD: tests/mutantes/v049-placar-duracao.json, tests/test_placar_duracao.py, tests/test_testes_tocados.py
... contagem: não prova (passa na base)=1; prova (API ausente)=2; prova (asserção)=2; prova (exceção)=3
```
Sete testes novos de comportamento caem na base; o oitavo (`test_stdout_igual_ao_de_antes`) é a guarda de que a saída não mudou e passa nos dois lados por construção.

## Mutação (lida no CI, a rodada local foi recusada por carga)
Job `mutação (specs do diff) (tests/mutantes/v049-placar-duracao.json)`, run 49534908305, pass:
```
PDU-M1 · morreu · scripts/placar-mutacao.py:138
PDU-M2 · morreu · scripts/placar-mutacao.py:138
PDU-M3 · morreu · scripts/placar-mutacao.py:113
PDU-M4 · morreu · scripts/placar-mutacao.py:154 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
PDU-M5 · morreu · scripts/placar-mutacao.py:141
PDU-M6 · morreu · scripts/placar-mutacao.py:141
```
Seis de seis mortos, nenhum sobrevivente. Conferência da lista contra o diff: cada guarda mudada tem mutante (relógio monotônico, piso em 0, `ceil`, linha do total, stderr, marca de recusada). O acúmulo `gasto_total += gasto` não tem mutante próprio, mas o total é conferido em dois testes (soma entre 3 e 6 s e `ceil(0,6)=1`).

## Janela de carga
Sem E2E nem medida de velocidade nesta rodada; o teste novo tem tolerância de +1 s por spec e o caso de fração usa relógio controlado, sem sono. Carga lida no cgroup (sem PSI, `cpu.stat`) ao fim: `usage_usec 210475114825`, sem início para comparar; a rodada local de mutantes foi recusada por carga e não vale, a evidência de mutação é a do CI.

## Observações
O pedido registra "escopo fora: 1 linha em `bin/forge-testes`" e "log de mutação sem head=": a linha do mapa é a única mudança fora do núcleo; o log do CI traz `base=` e `rev=` (rev do merge do CI, diferente do head do PR), sem impacto no veredito.

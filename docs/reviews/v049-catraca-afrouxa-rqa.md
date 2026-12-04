---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-afrouxa-rqa
commit: 3d795a19cd91c5f47cdcb6278729c0111688ab4d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, PR 1187 (I-230, conserto C1)

Etapa E1.229. Lidos o documento de ataques `docs/security/v049-catraca-afrouxa-rqa-ataques.md` e o diff `58124e9e..3d795a19` (`tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v049-catraca-afrouxa-rqa-2.json`, `changelog.d/`).

## Achados
- A1 (recomendado) tests/catraca.py:2608 · violação de regra não declarada no título cai no rc 1 sem linha que diga que o rótulo não a libera por falta do ID no `[afrouxa-regra: ...]`; o autor de T1 vê o mesmo texto de antes. Uma linha `catraca: não declarada no título: <ID>` fecha o sinal.
- A2 (recomendado) tests/catraca.py:302 · as mensagens de R-CONTRIB (`:302`) e R-NEUTRO (`:278`) ainda dizem só "peça o rótulo ao dono"; com o I-230 o rótulo só vale com o ID declarado no título, como o `msg_guarda` (`:1074`) já diz.
- A3 (recomendado) .github/workflows/catraca.yml:7 · com o C1 o título passa a decidir e a catraca reroda no `edited`: o autor que renomeia depois do rótulo acrescenta o ID (T3). O C2 está adiado pela E1.223; confira que o cartão dele existe no quadro.

## Sondas

## Parecer
**Aprovado.** Faz o que a E1.223 pede, nem mais: os IDs `R-...` lidos só de dentro do `[afrouxa-regra ...]` (`tests/catraca.py:2605-2606`), a marca sem ID ou a ausência dela declarando só R-CONFORMIDADE (`:2607`), e a violação não declarada somada a `custo` (`:2608`). Como `custo` já guarda os três caminhos de liberação (rótulo depois do push, rótulo pelo conteúdo e PR mesclado) e a espera (`:2610`, `:2620`, `:2628`), uma linha só fecha T1 e T2 sem duplicar a guarda. R-CUSTO e a falha do git continuam fora. O caminho do protegido sem marca (`so_protegido`) continua igual, porque toda "mudança em <arquivo>" é R-CONFORMIDADE (`msg` em `:63`; `regra_*` em `:254-616`). O C2 (`renamed`) fica de fora por decisão registrada na E1.223, e o teste (d) vai com ele.

- Tamanho: 8 linhas de código em `tests/catraca.py` (as demais são teste, spec e changelog), um comportamento só, dentro do H1.
- Testes (a), (b), (c) e (e) em `EsperaNaoEVermelho`: (b) sonda o ID fora da marca e colado a outra palavra (`XR-QA`, `R-QAx`); (c) prova o corpus legítimo (rc 0 com o rótulo, rc 3 sem ele). As duas trocas de literal (`R-CONTRIB ADR 0003`, `test_catraca.py:5136` e `:5503`, e o `PR_TITULO` do `LinhaDeComando`, `:2481`) só acompanham a regra nova, sem asserção afrouxada.
- Rodados à mão: os 5 testes tocados de `EsperaNaoEVermelho` deram `Ran 5 tests ... OK`. `bin/forge-mutante tests/mutantes/v049-catraca-afrouxa-rqa-2.json`, rodado com a carga abaixo de 8, deu M1 `morreu` (`:2607`), M2 `morreu` (`:2608`) e M3 `morreu` (`:2608`), rc 0. O `--cobertura --base 58124e9e` mostra as duas guardas `coberta`.
- CI do head: run 47317280610 `success`, suíte 10/10, instalação e verificações longas verdes; catraca (conferência) run 47319888175 `success`; só `bateria (espera parecer)` pendente, como se espera.

- ci: 3d795a19cd91c5f47cdcb6278729c0111688ab4d verde

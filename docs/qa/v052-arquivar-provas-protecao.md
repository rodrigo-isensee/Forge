---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-protecao
commit: 88493b2d2630a1270d3d0c6f2fcfc5494d87f01a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, E900.1400 (PR 2025, guarda da parte arquivada), volta 1

Aprovado. Os dois achados da volta anterior (sobre ed7a5c10146b) fecharam, e não achei defeito novo no que mudou.

- A1 da volta anterior (Write em pedido CRLF com a referência): fechado. O Write idêntico, o que anota e o que abre etapa passam (código 0; em ed7a, código 2).
- A2 da volta anterior (linha protegida depois de CR solto saía por Edit ou Write): fechado. Recusa a remoção e a troca (código 2; em ed7a, código 0), e o mesmo vale para VT, FF, U+001C, U+0085, U+2028 e U+2029.

afrouxamento real: não. Contra a base 7b8e773c, nenhum dos 286 casos da sonda passa no head e era recusado na base; o head só recusa mais. As specs de mutantes editadas reapontam a mesma guarda para o código novo, e a isenção declarada é coberta por dois mutantes.

- ci: 88493b2d2630a1270d3d0c6f2fcfc5494d87f01a verde
<!-- gh pr checks 2025: suíte nas 10 partes, mutação das specs do diff, instalação, catraca (conferência) verdes; pendem só os status que esperam o parecer e o rótulo -->

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Write em CRLF com a referência não é recusado | CT-01 | CRLF e CR duplo antes de LF | passou |
| linha protegida depois de quebra que não é LF não sai nem muda | CT-02 | 7 separadores, 5 tipos de linha | passou |
| referência e linha protegida não se escrevem nem saem | CT-03 | LF, CRLF, CR duplo, CR | passou |
| edição legítima do registro em LF segue passando | CT-04 | registro real | passou |
| edição legítima do registro em CRLF segue passando | CT-04 | registro convertido para CRLF | passou (ver Fora do diff) |
| tempo do hook no registro real | CT-05 | 773 mil bytes | passou |

## Cenários e resultado real
- CT-01 a CT-03: 286 chamadas do hook (Write, Edit, MultiEdit) no head, em ed7a5c10146b e na base 7b8e773c. No head, 285 deram o esperado. A exceção é o Write que converte para LF um arquivo CRLF com selo: recusa no head, em ed7a e na base.
- CT-04: cópia do `docs/pedidos/v052.md` real (773245 bytes, nenhuma quebra além de LF): Write idêntico, Write que anota, Edit que anota no fim e Edit sob um título saem com código 0 em LF e em CRLF.
- CT-05: mediana de 9 rodadas alternadas, CPU das três checagens do hook (head, ed7a, base): Edit 0,111, 0,077 e 0,070 s; Write 0,081, 0,059 e 0,052 s. Carga pelo `cpu.stat` do cgroup, início e fim: usage_usec 832338375628 e 832365859917; nr_throttled 1925510 e 1925579. Vale como comparação.

## Testes locais
`python3 -B -m unittest tests/test_partes_protegidas.py tests/test_historico_sem_remover_selo.py tests/test_decisao_a_mao_recusada.py`: `Ran 38 tests in 76.117s`, `OK`.

## Vermelho antes do verde
`bin/forge-testes --vermelho ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b --modulos test_partes_protegidas`:

```
vermelho: base=ed7a5c10146b head=88493b2d2630 módulos=test_partes_protegidas (restrito por --modulos)
tests.test_partes_protegidas.PartesProtegidas.test_quebra_crlf_anota_e_nao_forja · H=ok · B=falha · prova (asserção)
tests.test_partes_protegidas.PartesProtegidas.test_toda_quebra_dos_leitores_separa_linha · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=2
```

## Mutantes
`bin/forge-mutante tests/mutantes/v052-arquivar-provas-protecao.json` (a vez no semáforo não saiu no sandbox; a ferramenta mediu folga e seguiu):

```
forge-mutante: pedido=v052 rev=88493b2d2630 spec=14996e1e1b091735f1c593ceac9279d6620814adcd577993cb043774e90ce4ca
16 mutantes, 16 com "morreu", nas linhas de hooks/conformidade.py:
64, 65 (dois), 67, 70, 75, 87, 1850, 1853, 1854, 1878, 1883, 1920, 1954, 1956, 2057
rc=0
```

`bin/forge-mutante --cobertura --base 7b8e773c2ca6d9a7f1e3442189a0a554fe9bdb72`: as condições mudadas saem como `coberta` ou `isenta`, sem linha descoberta. As demais specs editadas ficam pela mutação do CI neste head.

## Fora do diff
Em arquivo CRLF, o Edit que acrescenta uma linha logo depois de `brief selado`, `entrega conferida` ou `parecer conferido` é recusado (código 2), no head e na base 7b8e773c. Não é regressão deste PR nem segura o parecer. Os registros de hoje são LF.

## Limites
- Suíte inteira: a do CI neste head.
- Sem telas: acessibilidade não se aplica.

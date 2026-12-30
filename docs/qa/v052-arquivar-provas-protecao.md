---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-protecao
commit: ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, E900.1276 (PR 2025, guarda da parte arquivada)

Reprovado por um defeito: o Write em pedido ou parte de quebra CRLF que tem a referência é recusado, mesmo sem mudar nada.

- ci: ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b verde
<!-- gh pr checks 2025: suíte 10 partes, mutação das specs do diff, instalação, bateria (passos) e catraca verdes; o que pende ou falha é de parecer -->

afrouxamento real: não

## Achados
- A1 (bloqueante) hooks/conformidade.py:1866 · Write em pedido CRLF com `Provas arquivadas`, idêntico ou só anotando, recusa como linha escrita à mão; a base aceita. O `content` leva o CR no fim da referência e o `antes` é lido sem ele. O Edit passa. Ler os dois lados com a mesma quebra.
- A2 (recomendado) hooks/conformidade.py:1973 · pré-existente para o selo e não coberto para a referência: linha protegida depois de CR solto sai por Edit ou Write (rc=0, base e head); a conta da remoção não lê CR como quebra.

## Defeito A1, passos
Severidade média (há contorno pelo Edit). Dono: autor do PR (tech-lead).
1. `docs/pedidos/p1.md` com CRLF: `# Pedido p1`, vazio, `## Histórico`, a linha `Provas arquivadas: docs/pedidos/arquivo/p1-historico-9.md <64 hex> (3 linhas)`, `- 2026-10-30: aberto`.
2. Hook `conformidade`, `PreToolUse` do Write, com `content` igual ao arquivo (ou acrescido de uma nota em CRLF).
3. Esperado: rc=0. Obtido no head: rc=2, `R-CONFORMIDADE: linha brief selado, entrega conferida ou Provas arquivadas escrita à mão no pedido`. Na base fbffd914: rc=0.
4. Controles no head: Edit que anota, rc=0; o mesmo Write sem a referência (só com o selo), rc=0.

Os registros de hoje são LF (o v052 tem 0 CR): o defeito atinge quem tem o arquivo em CRLF.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 pedido e parte: mesma resposta por Write, Edit, MultiEdit | CT-01 | LF, CRLF, CR solto | passou: 0 divergências |
| CA-2 nada recusado na base passa no head | CT-02 | pedido e parte | passou: 0 casos |
| CA-3 dia a dia não trava | CT-03 | registro real, LF | passou em LF |
| CA-3 dia a dia não trava em CRLF | CT-04 | CRLF com a referência | falhou (A1) |
| CA-4 parte e referência não saem, não mudam, não se escrevem à mão | CT-05 | projeto e sessão do Forge | passou |
| CA-5 linha escondida por CR solto | CT-06, CT-07 | acrescentar e remover | acrescentar passou; remover não recusa (A2) |
| CA-6 tempo do hook no registro real | CT-08 | 703 mil bytes | passou |

## Cenários e resultado real
- CT-01 e CT-02: 23 trocas x 3 ferramentas x 3 quebras x 2 alvos = 414 chamadas, no head e na base fbffd914. Head: pedido e parte iguais em todas. Base recusa e head aceita: 0 no pedido, 0 na parte. O head recusa a mais em 60 casos do pedido (referência, CR solto e os Write de A1) e 148 da parte.
- CT-03 (cópia do registro): anotar por Edit e por Write, abrir etapa por Edit e MultiEdit, corrigir texto comum e criar pedido novo: rc=0 no head e na base. O original não recebeu nada da sonda (mudou no meio por outra escrita).
- CT-04: o passo a passo de A1.
- CT-05: `python3 -B -m unittest tests/test_partes_protegidas.py` no head: `Ran 10 tests ... OK`.
- CT-06: selo, referência e decisão novos depois de CR solto recusam por Write, Edit e MultiEdit (dentro do CT-01).
- CT-07: arquivo LF com `nota<CR><linha protegida>`; tirar a linha por Edit ou Write: rc=0 (selo e referência). Em arquivo todo em CR, o mesmo.
- CT-08: 5 rodadas alternadas, mediana head/base em segundos: anotar Edit 0,92/0,89; anotar Write 1,07/1,00; etapa Edit 0,99/0,82; MultiEdit 0,90/0,89; texto 0,80/0,78; pedido novo 0,48/0,49. Carga pelo `cpu.stat` do cgroup, início e fim: usage_usec 752829873034 e 753038517590; nr_throttled 1736784 e 1737306 (522 dos 522 períodos, máquina saturada). Vale como comparação, não como tempo absoluto; a 1.ª rodada deu o mesmo quadro.

## Vermelho antes do verde
Restrito a dois testes por `-k` (a rodada inteira passou do prazo de 170 s do brief):

```
vermelho: base=fbffd9141e51 head=ed7a5c10146b módulos=test_partes_protegidas (restrito por --modulos e pelo filtro -k 'test_referencia_nao_sai' -k 'test_parte_nao_sai')
tests.test_partes_protegidas.PartesProtegidas.test_parte_nao_sai_nao_muda_e_nao_se_forja · H=ok · B=falha · prova (asserção)
tests.test_partes_protegidas.PartesProtegidas.test_referencia_nao_sai_nao_muda_e_nao_se_escreve · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=2
```

## Mutantes
Rodada: a do CI neste head (`mutação (specs do diff)`, as 6 specs, verde). Local, só `bin/forge-mutante --cobertura --base fbffd914`: as condições mudadas saem como `coberta`, sem linha descoberta. Nenhum teste cobre o Write CRLF com a referência (A1).

## Limites
- Testes locais: só `tests/test_partes_protegidas.py` e as sondas acima; o resto é o check-run do CI.
- Sem telas: acessibilidade não se aplica.

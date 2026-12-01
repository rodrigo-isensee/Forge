---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 5868ab882f2763bf6562326b10016b71f3d737a6
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 erros pela ferramenta, P2 (PR 1102, E14.1153, volta 2)

- ci: 5868ab882f2763bf6562326b10016b71f3d737a6 verde

Revalidação do delta `a9e9a98c..5868ab88` (domínio do QA: `bin/forge_erros.py`, `tests/test_forge_erros.py`, `tests/mutantes/v048-erros-p2-6.json`). Plano e tabela da 1ª rodada seguem válidos; o delta acrescenta a obrigação da sonda S2 da segurança. Regra `R-QA`.

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Segurança S2: a linha `+` do conserto só quebra no `\n` do git (CR, FF, U+2028, U+0085 ficam dentro); a marca depois do separador não escapa | ConsertoSemVermelho.test_marca_depois_de_cr_ff_ou_separador_unicode_na_mesma_linha_recusa (4 subcasos) | separadores de linha do modo texto e do `splitlines` | passou |
| Spec -6 M42 (`split("\n")` → `splitlines()`) e M43 (leitura em bytes → CR vira quebra) | o mesmo teste | mutante por linha de guarda mudada | morreram |
| Ids dos mutantes únicos no conjunto das specs do pedido (`forge-mutante`) | rodada das 6 specs numa só | id repetido | FALHOU (A1) |

## Cenários e resultado real
- Vermelho antes do verde (log `/root/.forge-contrib/wt/vermelho-v048-erros-p2-qa3.log`): `bin/forge-testes --vermelho a9e9a98c21b8caa900430eb78698f69e8374f66f --modulos test_forge_erros` → `vermelho: base=a9e9a98c21b8 head=5868ab882f27 módulos=test_forge_erros`; `contagem: não prova (passa na base)=48; prova (asserção)=1`; rc=0. O teste novo prova (H=ok, B=falha).
- Mutação do delta (log `/root/.forge-contrib/wt/mutantes-v048-erros-p2-qa3-6.log`): `bin/forge-mutante --processos 3 --base a9e9a98c… tests/mutantes/v048-erros-p2-6.json` → `base=a9e9a98c… mb=a9e9a98c… rev=5868ab88…`; M42 `morreu · bin/forge_erros.py:276`, M43 `morreu · bin/forge_erros.py:174`; rc=0.
- Rodada das 6 specs juntas (log `/root/.forge-contrib/wt/mutantes-v048-erros-p2-qa3-todas.log`, e também com `--base`): `forge-mutante: spec inválida; nada foi executado. - id de mutante repetido entre as specs: M42, M43`; rc=2. O M42 e o M43 novos de `-6` colidem com os de `tests/mutantes/v048-erros-p2-4.json`; o conjunto do pedido não roda, e a spec dividida exige id único (skill, "Mutantes declarados").
- CI: `gh pr checks 1102`, runs 46701779385 e 46701877381 com headSha `5868ab88…` (igual ao Revisar-sha): suíte 1 a 10/10, python 3.14, instalação, passos, pareceres, verificações longas, teto de pulados, catraca e conferência verdes; `bateria (espera parecer)` pendente (espera este parecer). O CI não pega a colisão de ids.
- Linhas de guarda mudadas (`:174`, `:276`): cada uma tem mutante (M43, M42).

## Achados
- A1 (bloqueante) tests/mutantes/v048-erros-p2-6.json:66 · ids M42 e M43 repetem os de v048-erros-p2-4.json (linhas 36 e 46): `forge-mutante` recusa o conjunto (rc=2, nada executa). Renumerar os dois de -6 para M47 e M48 (ids únicos); não muda código nem teste.

## Notas
- Sem bug de produto: o código da S2 e o teste estão corretos; M42 e M43 morrem isolados. Reprova só pelo A1 (spec de teste, do autor).
- `forge-check proximo --etapa E14.1153` recusa a etapa de 4 dígitos (defeito conhecido), sem efeito no parecer.

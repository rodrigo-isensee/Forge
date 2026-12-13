---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: 23684984a9247b38fba238fccde1e341171e4273
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (uso da cota de CPU, PR 1436, revalidação E1.1879)

Gatilhos: controle do Forge (medida de carga do semáforo do mutante, `bin/forge_apoio_testes.py`, ainda sem chamador).

- ci: 23684984a9247b38fba238fccde1e341171e4273 verde (run 49155088019: suíte 10/10, baterias, instalação, teto de pulados; catraca 49155088032 verde).
- Delta lido: `7e965404..23684984`, um commit (E1.1864): `bin/forge_apoio_testes.py` (`:40-44` e `:99-102`), três testes em `tests/test_mutante_uso_da_cota.py` (`:181-198`) e `tests/mutantes/v049-mutante-uso-da-cota-4.json`. A rodada anterior fica no git (parecer reprovado em 7e965404).
- Rodado aqui: as sondas S1 a S3 no código de 7e965404 (reproduzem as exceções) e no de 23684984, mais variações fora da faixa; os três testes novos (no módulo, 25 testes, OK). A prova completa é o CI.
- Contagem por severidade: crítica 0, alta 0, média 0, baixa 0, informativa 1 (A3, recomendado não explorável).

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. `_cota_em_cpus` pega `ArithmeticError` na divisão (`:40-43`) e devolve None para razão 0.0 (`:44`); S1 e S2 dão None em `uso_da_cota_de_cpu` e em `limites_do_cgroup`; testes `test_periodo_enorme_da_none` e `test_cota_enorme_da_none_nas_duas_funcoes`.
- A2 (bloqueante): corrigido. A conta final pega `OverflowError` (`:99-102`); S3 dá None; teste `test_usage_enorme_da_none`.

## Ataques do brief
1. S1 e S2 refeitas: período de 401 dígitos e cota de 401 dígitos dão None nas duas funções, sem `ZeroDivisionError` nem `OverflowError`; no código de 7e965404, as mesmas entradas levantam as duas exceções (reproduzido). Cota de 5000 dígitos também dá None (o limite de conversão de inteiro vira `ValueError`, já pego em `:36`). Legítimo `200000 100000` segue 0,5 e 2 CPUs.
2. S3 refeita: `usage_usec` de 401 dígitos dá None em `uso_da_cota_de_cpu` (antes `OverflowError`).
3. `razao != 0` não deixa passar razão negativa nem NaN: cota e período são inteiros, barrados por `<= 0` em `:38` antes da divisão (sondas `-5 100000` e `5 -100000` dão None); divisão de inteiros nunca dá NaN nem infinito (o estouro levanta e cai em `:42`); `nan inf` no texto não passa por `int()` (`:35-37`). Para inteiros positivos, `!= 0` e `> 0` coincidem.

## Achados
- A3 (recomendado) bin/forge_apoio_testes.py:101 · não explorável: só OverflowError é pego; cota subnormal (cpu.max "1 1" e 323 zeros) com relógio injetado de Δt 1e-13 dá ZeroDivisionError. Com o relógio e a espera padrão (3 s) o denominador nunca zera. Correção: except ArithmeticError.

## Sondas

## Detalhe dos achados
A3. Evidência: sonda em `$TMPDIR` chamando `uso_da_cota_de_cpu` com `raiz` forjada, cota `1/10^323` (subnormal, positiva, passa em `:44`) e `relogio` injetado com instantes 100,0 e 100,0+1e-13: `(t1 - t0) * 1_000_000 * cpus` arredonda a 0.0 e `:100` divide por zero. Caminho de ataque: nenhum; exige `FORGE_CGROUP` do dono e um relógio que não é o padrão (só os testes injetam), e com `JANELA_DA_COTA_S = 3` o produto mínimo é cerca de 1e-317, nunca zero. Severidade: informativa. Correção mínima: `except ArithmeticError` em `:101`, como em `:42`. Esforço: P. Dono: autor do PR (cartão; não bloqueia).

Informativo, fora do delta e sem achado: a mesma cota subnormal com o relógio padrão dá uso infinito (`3000000` µs sobre ~1e-317); a fração sem teto já estava registrada na rodada anterior e infla, o que aperta o semáforo (falha para o lado seguro).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredo, SAST e de workflow fora do PATH (lacuna registrada; o delta não toca workflow, dependência nem segredo). Revisão estática do delta `7e965404..23684984` e sondas locais.

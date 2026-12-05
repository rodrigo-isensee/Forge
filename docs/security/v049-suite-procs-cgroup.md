---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-suite-procs-cgroup
commit: 819a8d2dd5a588fae9baaf03c294e9ff358b7413
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 suite-procs-cgroup (E1.322, PR 1201, rodada 2)

Rodada 1 (E1.312, `4000ec6a`): reprovado pelo A1; o texto fica no git (cf626ff1).

## Delta lido
- `forge-check parecer delta`: intervalo 4000ec6a..28e2ef72; no domínio só `scripts/suite-paralela.py` (:284-:291); fora do domínio `tests/test_suite_paralela.py` e `tests/mutantes/v049-suite-procs-cgroup.json`, lidos só para conferir a isenta.
- ci: 28e2ef72882aaac609437b00c1dd86359372b292 verde

Afrouxa: não. Nenhuma regra, catraca, teste ou mutante sai; a isenta só troca a prova da condição apagada da base por mutantes da atribuição e dos dois usos dela, e a completude (scripts/suite-paralela.py:214) segue igual.

## Gatilhos
Gatilhos: controle do Forge, scripts da catraca (suíte paralela)

## Estado dos achados anteriores
- A1 (bloqueante, rodada 1): fechado. `alta` é medida antes da folga (scripts/suite-paralela.py:284), `teto = min(2, base)` com carga alta (:285), e o ramo da folga só volta com `n <= teto` (:288); acima do teto cai em `if alta` (:290), que devolve o mesmo teto. Sonda S1 no 819a8d2d: `numero_de_processos({}, 4, 4.0, 12.0, 16.0, 12.0)` dá (2, carga alta), igual ao de folga None. Gerador: 2080 combinações (nproc 1..8, carga baixa, no limite, alta e None, memória de 0.5 a 40 GB, folga None, negativa, 0 e de 0.5 a 100 GB) contra o oráculo `min(teto, max(1, folga // 4))`: 0 divergências, N sempre entre 1 e o TETO.

## Isenta da :282 da base
`forge-mutante --cobertura --base ba53eebf --rev 819a8d2d` (rc 0): a isenta cruza só a condição apagada `if carga_alta(...)` da base :282 (ISENTA-POR-TEXTO, uma condição por isenta); as quatro condições novas (:285, :286, :288, :290) saem cobertas por M3, M1, M2 e M4, nenhuma pela isenta. O trecho aparece no 819a8d2d uma vez fora da definição (:284), numa atribuição, não condição. O ramo que a isenta deixa sem mutante próprio é provado por M5 (`alta = False`), que rodei à mão, sozinho: `M5 · morreu · scripts/suite-paralela.py:284`. A isenta não esconde ramo sem prova.

## Pontos verificados sem achado
- FORGE_SUITE_PROCS segue antes de qualquer medida (:278-:282); nenhum caminho dá N=0 nem N acima do TETO.
- Testes afetados no 819a8d2d: `tests.test_suite_paralela`, 77 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, `forge-mutante --cobertura` e um mutante (M5) à mão, sondas locais na biblioteca padrão; sem varredura de segredo (o delta não toca configuração nem credencial).

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-suite-procs-cgroup
commit: 4000ec6aa84690185f2229bcf9e7977b80bfef5b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 suite-procs-cgroup (E1.312, PR 1201)

Diff lido: ba53eebf..4000ec6a (scripts/suite-paralela.py, scripts/suite-partes.py, tests/test_suite_paralela.py, tests/mutantes/v049-suite-procs-cgroup.json, changelog.d/). Parecer independente dos de review (73c77ba6) e QA (63065b21); chego ao mesmo defeito por sonda própria.

Afrouxa: não. Nenhuma regra, catraca ou teste sai; o número de processos só muda a partição, e a completude (scripts/suite-paralela.py:214, `conferir_completude`) segue conferindo que o discover e os processos rodaram os mesmos testes, com qualquer N. O defeito A1 é de disponibilidade (o teto de carga do R-TETO deixa de valer numa faixa), não de cobertura.

## Gatilhos
Gatilhos: controle do Forge, scripts da catraca (suíte paralela e partes)

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:284 · a folga do cgroup volta antes de carga_alta: com folga entre 4 e 4*base GB e carga alta, N sobe acima do min(2,base) de antes (sonda S1: 3 em vez de 2); a guarda de carga do R-TETO some nessa faixa, a mesma queda do contêiner de 04/12

## Sondas
- S1 · numero_de_processos({}, 4, 4.0, 12.0, 16.0, 12.0) no 4000ec6a · espera: (2, carga alta), o mesmo de folga_cgroup=None · obtido: (3, folga do cgroup (12.0 GB livres, 4 GB por processo)); com None, (2, carga alta)

## Detalhe dos achados
**A1.** Evidência: scripts/suite-paralela.py:284-286 retorna antes da checagem de carga_alta em :287. Caminho: não há atacante; é regressão de disponibilidade do posto local (STRIDE D) num controle do Forge: contêiner com limite de 16 GB, 12 GB livres, load no teto, roda 3 processos onde antes rodava 2. Severidade: média (derruba a sessão e os agentes, o incidente que o PR conserta). Correção mínima: a folga do cgroup é um teto a mais, não um atalho; calcular `n = base` ou `min(2, base)` pela carga_alta e então `n = min(n, max(1, int(folga_cgroup // GB_POR_PROCESSO)))` quando há folga, com a origem citando o que limitou; teste novo: carga alta com folga 12 GB e base 4 dá 2. Esforço: P. Dono: o autor do E1.305.

**Pontos verificados sem achado:**
- FORGE_SUITE_PROCS segue com prioridade: é lido antes de qualquer medida (scripts/suite-paralela.py:278-282); sonda: `FORGE_SUITE_PROCS=4` com folga 0.5 GB dá (4, FORGE_SUITE_PROCS); o teste novo cobre o caso com "3".
- Leitura do /sys/fs/cgroup (bin/forge_apoio_testes.py:13, fora do diff): só leitura, valores inteiros, erro de formato vira None (o chamador cai no comportamento do nó). Entrada hostil ao N: folga negativa ou 0 dá 1; ninguém consegue N=0 nem N>TETO por esse caminho. Escrever no cgroup ou apontar FORGE_CGROUP (já existente) só reduz o N, efeito igual ao de FORGE_SUITE_PROCS=1, sem pular teste.
- Suíte do CI: o CI particiona por job (10 partes) e a completude barra teste ausente; N menor só deixa a parte mais lenta, e o prazo estourado reprova, não aprova.
- Mutante da spec (tests/mutantes/v049-suite-procs-cgroup.json, a guarda de scripts/suite-paralela.py:284), rodado à mão, um só, numa cópia do 4000ec6a: o teste `test_cgroup_apertado_cai_para_um_processo` cai (FAILED, failures=1); sem a mutação, `tests.test_suite_paralela.Logica` passa (9 testes, OK).
- CI do PR no head 63065b21 (só pareceres depois do 4000ec6a): todos os checks pass, e2e (instalação) incluso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais na biblioteca padrão; nenhuma varredura de segredo necessária (o diff não toca configuração nem credencial).

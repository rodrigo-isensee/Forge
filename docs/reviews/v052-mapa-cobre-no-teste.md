---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: 9298dca1a85f7125e209786573641508f2846eec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, o módulo de teste declara em `COBRE` o que cobre, 3.ª rodada (E900.161, PR 1746)

## Parecer
Aprovado, sem achado novo. Os três achados da rodada anterior estão corrigidos.

afrouxamento real: não. Comparado com a develop, nenhuma regra, teste ou guarda sai. O limite de 1.000 segue igual para os módulos; descontar as varreduras só mantém no plano local módulos que antes sairiam.

Li só o delta desde `abbcba502`, isto é, o commit `9298dca1a`. O merge `411306254` trouxe a develop `976351fa0` sem conflito e sem mudança própria; o que é dela não foi relido.

**1. A1, A2 e A3 estão corrigidos?** Sim.
- **A1:** `tests/test_mapa_calculado.py` monta o ambiente com `sem_git_herdado`, do ponto único `ambiente_git`. A leitura estática, que reprovava, passa aqui e no CI.
- **A2:** o segundo plano só é montado se algum módulo declara um caminho do diff ou tem o `COBRE` malformado. O teste conta os planos montados no comando inteiro: um sem declaração ou com declaração de outro caminho, dois nos outros casos.
- **A3:** o texto de uso e o `--help` dizem os dois cortes e mostram a forma do `COBRE`, com teste.

**2. O ajuste do limite está certo?** Sim. `limite_local` soma ao limite os testes das classes de `VARREDURAS` que o plano leva, e vale para o plano inteiro e para o plano sem o `COBRE`. O `corte_local` já as deixava fora da soma, então as três contas concordam. Conferi por sonda, em repositório de brinquedo: com 994 testes no plano, 2 da varredura e um módulo de 5 que entra pelo `COBRE`, o módulo fica.

O teste cobre 999, 1.000 e 1.001 testes, fora a varredura. Os mutantes caem pelo motivo certo, pela leitura:
- **`limite_local` sem o desconto:** o plano de 999 passa a ser cortado e perde o módulo que cita o arquivo.
- **Segundo plano sempre montado:** a contagem dá dois onde o teste espera um.
- **Corte sem olhar se alguém declara:** o plano vazio conta como dentro do limite, e o aviso passa a dizer que rodou o plano sem o `COBRE`.
- **Limite exato do plano sem o `COBRE`:** com `<`, o caso de 1.000 testes cai no corte essencial.

**3. O mutante de `tests/mutantes/v048-afetados-catraca-custo-4.json` só acompanhou a linha?** Sim. A troca segue sendo `>` por `>=`, com a mesma guarda e o mesmo teste; só o nome do limite mudou. O teste dele monta 1.000 testes exatos sem varredura, onde o limite novo vale o mesmo que o antigo.

**4. O corpo do PR segue verdadeiro?** Sim. Conferi as 89 linhas novas e 19 a menos em `bin/forge-testes`, os 32 mutantes em 4 specs, as duas specs antigas ajustadas e a ausência de `COBRE` no repositório. O fragmento descreve o ajuste do limite. O corpo declara que a comparação dos 500 caminhos e as medidas de tempo são de antes deste ajuste; não as refiz.

**Testes rodados aqui:** `tests.test_mapa_calculado`, `test_ambiente_git.LeituraEstatica`, `CobreDeclarado` e `VarredurasNoPlano` de `tests.test_testes_tocados` e o teste do limite exato de `tests.test_afetados_catraca_custo`: 37 testes, OK.

**Não verificado:** a saída de cada mutante no log da mutação; li o resultado dos seis jobs, todos verdes.

- ci: 9298dca1a85f7125e209786573641508f2846eec verde

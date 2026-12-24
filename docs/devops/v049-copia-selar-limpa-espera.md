---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: b26da56e388be21e9229ab0eaa64a0ef5129215d
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: v049-copia-selar-limpa-espera (E1.3469, PR 1679)

Revalidação da volta 1. Rodada 1 (E1.3459): reprovado em `dced0707`, por A1; o texto dela está no commit `f19be633`.

## Revalidação (head b26da56e)
**Aprovado.** `forge-check parecer delta` deu `dced0707..b26da56e`; no meu domínio, só `bin/forge-copia`. Fora dele, li o teste novo, que prova o A1.

**A1, resolvido.** A conferência da espera chama `manifesto(..., sobe=True)`: o `OSError` de uma subpasta sobe, a rodada diz `ilegível (OSError: ...)` e a espera íntegra fica; sem o erro, a rodada seguinte a promove. Os testes da classe `LimpaEspera` cobrem a minha sonda (EIO no `os.open` da subpasta) e a falta de descritor. Rodei a classe com HOME e TMPDIR próprios: 14 testes, OK. Os outros usos de `manifesto()` não passam `sobe` e não mudam.

**Resto do delta.** O `registro.json` sai por último, então o apagar que cai no meio continua sendo dito na rodada seguinte. O `instalar.json` vigente sem `modelo.conferencia` ou `modelo.ausentes` recusa a espera sem apagá-la. As duas mudanças só fazem apagar menos ou avisar mais, e atendem as recomendações citadas na rodada 1.

**A sobra dita em toda rodada: aceitável na rotina.** É a espera parcial que perdeu outro arquivo (o lockfile, por exemplo) e passa a ser recusada por `OSError`. Ela não é muda, não vira modelo e custa só disco; o `deps --selar` é manual e a criação automática de espera segue desligada (`ESPERA_AUTOMATICA = False`). O prazo de 7 dias ainda não existe: é o corte P4.5, fora deste PR. Até lá ela fica sem limite de tempo e, se incomodar, a pasta que a linha nomeia em `deps-espera/` se apaga à mão. O mesmo vale para a espera com subpasta que não abre.

**Operação e volta.** Sem mudança no que a rodada 1 descreveu: quem apaga é só o `deps --selar` sem `--seco`; a perda é refazer uma instalação; a volta é não rodá-lo e reverter por PR na `develop`. Não rodei o comando sobre o estado real.

**Rótulo.** O PR segue com `afrouxa-regra` sem afrouxamento real. Vale o dono ou o `tech-lead` retirá-lo, para o PR não entrar na lista de rotulados da release.

**Afrouxamento real: não.** A catraca no modo `regras`, local, da base `4a1ecb57` ao head revisado, sai 0; nenhuma regra, trava ou teste sai ou enfraquece.

**CI e ferramentas.** No head revisado, suíte nas dez partes, mutação nas quatro specs, instalação, verificações longas e a última rodada da catraca estão verdes. O PR não toca `.github/`, `Dockerfile`, `compose` nem IaC: `actionlint`, `zizmor` e `docker build` não se aplicam.

- ci: b26da56e388be21e9229ab0eaa64a0ef5129215d verde

## Custo e rollback
Sem workflow, runner, serviço, cache ou artefato novo (`R-CUSTO`). Volta: a de "Operação e volta".

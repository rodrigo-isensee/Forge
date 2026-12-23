---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: dced07076f35102fde23e8419351ac94ba36ae53
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: v049-copia-selar-limpa-espera (E1.3459, PR 1679)

## Achados
- A1 (bloqueante) bin/forge-copia:477 · apaga demais: erro de sistema numa subpasta é engolido pelo manifesto(), vira "não bate" e a espera íntegra é apagada sem volta; a P4.1 manda o erro de sistema ficar. Reproduzido com EIO em pasta temporária. Correção: subir o OSError na conferência.

## Detalhes
**Reprovado** por A1. É o mesmo defeito do A1 do review (E1.3456). A segurança (E1.3457) o marcou como não explorável; o motivo do bloqueio aqui é o requisito e o critério de reversão do próprio PR (espera íntegra apagada), não a segurança. O dano é só de cache.

**A1, a sonda.** Espera íntegra com uma subpasta `dm/sub`, `os.open` dela subindo EIO uma vez, `deps --selar` real num filho, com HOME e estado temporários. Saída: `recusada <chave>: o manifesto.json não bate com a pasta da espera (...); apagada`, código 0, espera fora do disco. A raiz do modelo com o mesmo erro fica, porque ali o `OSError` sobe.

**O que muda na rotina.**
- O `deps --selar` não roda sozinho: nada em `scripts/`, `hooks/` ou nos atalhos o chama. Roda à mão, fora do sandbox, no repositório principal.
- A criação automática de espera segue desligada (`ESPERA_AUTOMATICA = False`, `bin/forge-copia:670`).
- Sem `--seco`, roda com a trava da limpeza; com outra limpeza em curso, sai 2 sem tocar nada. Com `--seco`, não pega a trava e não escreve.

**Disco devolvido hoje: nenhum.** Leitura só: não existem `deps` nem `deps-espera` em `~/.forge-contrib`, `/workspaces/Forge/.forge` e `/root/Forge/.forge`; os outros projetos não foram olhados. O `--seco` sobre o estado real não foi rodado: a sessão está no sandbox, onde a ferramenta recusa o `--selar`, e a guarda não foi contornada. Quando houver espera, o `du` vai superestimar o ganho, porque ela é clone por blocos da instalação da cópia.

**Se apagar demais.** A espera apagada não volta; a perda é refazer a instalação. O modelo já promovido e as cópias não são tocados por este caminho. Para voltar atrás: parar de rodar o `deps --selar` sem `--seco` (ele é manual), reverter o commit por PR na `develop` e, se a versão já estiver na `main`, atualizar a cópia vigente pelo atalho (`jarvis-forge --atualizar-vigente`).

**Recomendações já registradas pelos outros portões**, sem linha própria aqui: apagar interrompido que perde o `registro.json` deixa sobra muda; e a falta de `modelo.conferencia` ou `ausentes` na versão vigente apaga a espera por motivo que não é do conteúdo dela.

**Rótulo.** O PR leva `afrouxa-regra`, posto às 15:31 UTC, mas não há afrouxamento. A catraca no modo `regras`, local, da base ao head revisado, sai 0; a falha da catraca no head anterior (`99a2c133a`) era guarda sem mutante declarado, que rótulo não resolve. Vale o dono ou o `tech-lead` retirá-lo, para o PR não entrar na lista de rotulados da release.

**Afrouxamento real: não.** Nenhuma regra, trava ou teste sai ou enfraquece; o A1 é defeito do comportamento novo.

**Ferramentas.** O PR não toca `.github/`, `Dockerfile`, `compose` nem IaC: `actionlint`, `zizmor` e `docker build` não se aplicam. A suíte inteira não foi rodada; vale a do CI.

**CI.** `gh pr checks 1679` no head revisado: suíte, mutação, instalação e catraca verdes; pendente só `bateria (espera parecer)`.

- ci: dced07076f35102fde23e8419351ac94ba36ae53 verde

## Custo e rollback
Sem workflow, runner, serviço, cache ou artefato novo (`R-CUSTO`). A rodada do CI no head usou cerca de 53 minutos nas dez partes da suíte. Volta: a de "Se apagar demais".

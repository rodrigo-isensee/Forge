---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-espera-vencida
commit: 9f40ad6664c98d947d9651cfba55b615ab5c87b7
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: v049-copia-selar-espera-vencida (E1.3507, PR 1685)

- ci: 9f40ad6664c98d947d9651cfba55b615ab5c87b7 verde

Aprovado, sem achado. Disco e operação melhoram: a espera que ficava para sempre agora tem prazo, e o que o PR deixa de sobra é pequeno.

**Afrouxamento real: não.** O PR apaga mais, mas não promove mais nada. Nenhuma regra, trava ou teste protegido muda; o M7 de `v049-copia-selar-seco.json` só acompanha a linha nova, e o LE27 é acréscimo. O job da catraca passou no head revisado.

## O que sobra
- **Vista órfã:** a espera que sai por outro caminho, ou a rodada morta entre apagar a espera e a `.vista`, deixa um arquivo de 0 byte em `<estado>/deps/<id>/`. Nada o lista nem o apaga até a P4.5. A limpeza futura dessa pasta (P4.4, P4.5) tem de contar com as `.vista` ao lado das âncoras.
- **Espera que não sai:** a `.vista` fica, a rodada diz `não consegui apagar` e tenta de novo na seguinte. Não é sobra muda.
- **Fora do PR:** nome fora de `<chave>-<16 hex>` fica sempre; sobras e modelo sem uso são P4.5 e P4.4.
- **Sem agendamento:** não achei chamada do `deps --selar` em `scripts/`. A espera só sai numa rodada feita depois do prazo, então 1 h e 7 dias são o mínimo, não o máximo. A primeira rodada com o código novo só cria as vistas: o que já está em `deps-espera/` não sai nela, salvo o que já saía antes (recusa pelo conteúdo e repetida).

## Custo de cada rodada
- **Máquina:** cada espera pendente é conferida de novo a cada rodada, o que já valia. Antes isso não acabava; agora acaba com o prazo. O PR acrescenta, por espera que fica, um `open` e um `fstat`, ou a criação de um arquivo vazio.
- **CI:** o run do head revisado levou cerca de 9 min de relógio e cerca de 1 h somando os jobs, com tudo verde. O repositório é público e o PR não traz workflow, runner, serviço, cache nem artefato (`R-CUSTO`). Cada parecer enviado na branch dispara outro run.

## Duas rodadas ao mesmo tempo
A rodada sem `--seco` toma o `flock` exclusivo de `<estado>/limpeza.trava`, sem esperar (`bin/forge-copia:994`). A segunda sai com rc=2, `outra limpeza em curso`, e repete-se depois. A trava é uma só para todos os projetos e é a mesma da varredura que apaga, então uma adia a outra. O `--seco` não toma a trava nem escreve; ao lado de uma rodada real, o que ele diz pode já estar velho.

## Se apagar demais, a volta
- A espera apagada não volta. É cache: a perda é refazer uma instalação, e a criação automática de espera segue desligada (`ESPERA_AUTOMATICA`).
- Para estancar: não rodar o `deps --selar` sem `--seco`; o `--seco` mostra antes o que sairia (`; apagaria`). Depois, reverter por PR na `develop` e levar pela release.
- O código anterior ignora as `.vista`. Num eventual reaplicar depois da reversão, as vistas antigas continuam contando a idade: rode antes o `--seco`, ou apague as `.vista` de `<estado>/deps/<id>/`.
- Relógio da máquina adiantado faz vencer antes; a perda é a mesma.

## Verificação
- **CI do head revisado:** suíte nas dez partes, mutação nas três specs, instalação, verificações longas e catraca, verdes.
- **Local:** as classes `EsperaVencida`, `LimpaEspera` e `PorProjeto`, com HOME, TMPDIR e estado temporários: 34 testes, OK. Não rodei o comando sobre o estado real. A trava conferi por leitura do código.
- **Ferramentas:** o PR não toca `.github/`, `Dockerfile`, `compose` nem IaC, então `actionlint`, `zizmor` e `docker build` não se aplicam.

## Custo e rollback
Sem custo de dinheiro. Volta: a de "Se apagar demais, a volta".

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-por-projeto
commit: fb780e25da3df8156ad267b2f399776e8d989e63
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-copia-ancora-por-projeto (PR 1669, E1.3435)

## Achados
- A1 (recomendado) bin/forge-copia:867 · O PR não diz o efeito da âncora solta com o modelo no lugar: a cópia instala a própria e a chave fica presa (modelo sem âncora recusa espera e promoção) até a PR 3 do desenho. Reproduzido por sonda. Só perde economia; declarar no corpo do PR.

## Parecer
Aprovado, com uma recomendação. **Afrouxamento real: não.** Li o diff inteiro de `c304887d0` a `fb780e25d`.

### Perguntas do brief
- **Quem lê e quem grava calculam a mesma casa: sim, em todas as entradas pedidas.** O id sai só de `pasta_das_ancoras`, usada em `do_modelo`, `para_espera` e `selar_esperas`. Os dois leitores tiram a casa do caminho real da cópia; `selar` a tira do caminho real do projeto ou de `~/.forge-contrib`.

| Entrada | Prova |
|---|---|
| clone, dois do mesmo origin | teste do PR |
| `~/.forge-contrib` como link | teste do PR (nesta máquina ela é um link) |
| caminho que não é UTF-8 | teste do PR |
| cópia do tipo worktree | sonda minha, OK |
| `deps --selar` rodado por um link para o projeto | sonda minha, OK |
| `deps --selar` rodado de dentro da cópia | sonda minha, OK |
| pasta de estado como link | sonda minha, OK |
| `<projeto>/.forge` como link | só leitura: o `deps --selar` recusa o nível que é link, como antes |

- **Só a linha 1 da §6: sim.** Não há limpeza, vista nem prazo no diff. `ocupada`, `prever`, `promover` e `marcar_uso` estão com o mesmo corpo.
- **Cada ataque com teste: sim.** Os sete da linha 1 estão em `PorProjeto` e em `Promover`; o link é testado em `<estado>/deps` e em `<id>`, na execução e na prévia. Com o `bin/forge-copia` da base, os 6 testes de `PorProjeto` falham; no head, passam.
- **Cada guarda com mutante: sim.** São 9 mutantes, e o log do CI diz que os 9 morreram. A `--cobertura` não acha condição mudada sem mutante. As specs antigas que apontam para o arquivo seguem com o trecho no lugar.
- **A espera automática segue desligada: sim.** `ESPERA_AUTOMATICA = False`, só o comentário mudou, e os mutantes dela continuam válidos.
- **Âncora solta.** Não é lida, migrada nem apagada, e o PR declara isso. O efeito não é só instalar a própria: ver A1. Alcance hoje: nenhum conhecido. Nesta máquina `~/.local/state/forge/deps` não existe, e a espera não nasce sozinha.
- **A docstring diz a verdade: sim.** Cabeçalho, `pasta_das_ancoras` e `criar_e_abrir` batem com o código. O comentário de `ESPERA_AUTOMATICA` perdeu "a separação por projeto" porque este PR a entrega.

### Outros pontos lidos
- **`criar_e_abrir` recursiva.** Agora cria também os níveis do meio, menos o primeiro. Para `<projeto>/.forge/deps` isso não cria `.forge` à toa: `deps-espera` já foi aberta antes, no mesmo caminho. Cada nível abre pelo fd do anterior, sem seguir link.
- **Por que não afrouxa.** Nenhuma guarda saiu. A espera que a âncora de outro projeto recusava passa a ser aceita, mas com a mesma conferência de conteúdo e contra o modelo e a âncora da própria casa.

### Checklist
- **Tamanho (H1).** +21 −12 em `bin/`, um comportamento.
- **À mão.** Só `PorProjeto` (6 testes, OK) e quatro sondas. Os mutantes não rodaram aqui: o semáforo recusou pela carga da máquina; vale o log do CI.
- **Commit.** Um só, coerente, com fragmento no changelog.

### Não verificado
- O caminho real da casa ser o mesmo dentro e fora do sandbox, com uma promoção real. O PR o declara, e a §9 do desenho o pede ao `devops-engineer` nesta PR. É o critério de reversão. Com a espera automática desligada, o erro só faria a cópia instalar a própria.

- ci: fb780e25da3df8156ad267b2f399776e8d989e63 verde
Do `gh pr checks 1669`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.

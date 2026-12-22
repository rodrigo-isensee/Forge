---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Review de devops: v049 (PR 1658, P2c da cópia leve: `forge-copia deps --selar` promove a espera, E1.3341)

- ci: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff verde

## Achados
- A1 (recomendado) bin/forge-copia:799 · morte antes do rename da âncora prende a chave até o P4: após o passo 1 sai "ilegível (FileExistsError)"; após o 2 o selar cala e a cópia diz "já tem modelo ou âncora". Nada diz o que apagar. Retomada manual nos Detalhes; pôr o P4 antes do P3.
- A2 (recomendado) bin/forge-copia:510 · o "Critério de reversão" do PR 1658 diz que reverter faz as cópias voltarem a instalar a própria; não faz: o C6a já está na base e segue usando o que foi promovido. Corrigir o corpo do PR com a volta em dois passos dos Detalhes.

## Detalhes
Aprovado. O diff não toca `.github/`, Dockerfile, compose nem IaC; o parecer é sobre a operação, pedido na E1.3341. A falha no meio é segura nos três passos: nenhuma cópia usa modelo sem âncora final, e nenhuma âncora nasce de um walk de `deps/`.

- **Onde roda.** Só fora do sandbox (`SANDBOX_RUNTIME` recusa com rc 2), no repositório principal e, até o P3, à mão: `forge-copia deps --selar --seco` e depois `forge-copia deps --selar`, pelo `bin/` da vigente, que só terá a promoção depois de publicada a versão que a traz. No Forge, as pastas são `~/.forge-contrib/deps-espera` e `deps`; num projeto, `.forge/deps-espera` e `.forge/deps`. As âncoras ficam em `${XDG_STATE_HOME:-~/.local/state}/forge/deps/`. Não muda pipeline, container nem deploy.
- **Saída e concorrência.** rc 0 inclui espera recusada: quem automatizar no P3 lê as linhas, não o rc. A trava é a do `varrer --apagar`; a segunda execução sai 2.
- **P2.4.** A âncora é a lista que `conferir_espera` comparou; o que mudar depois faz a cópia instalar a própria.
- **P2.7.** Destino ou âncora existente, de qualquer tipo, recusa sem trocar nada. A espera recusada fica no disco e, por ser completa, impede espera nova da mesma chave até ser apagada (P4).
- **P2.9.** `EXDEV` recusa sem copiar, e a `.novo` da rodada sai. `deps` e `deps-espera` são irmãs na mesma casa, então só acontece com montagem separada.
- **P2.8, o que fica em disco e como o dono retoma** (até o P4; `<casa>` é `~/.forge-contrib` ou `.forge` do projeto, `<estado>` é `${XDG_STATE_HOME:-~/.local/state}/forge`). Rodar fora do sandbox, sem outra limpeza em curso, só com a chave que a saída citou:

| Morreu depois de | Fica | Retomada | Sondado |
|---|---|---|---|
| criar as pastas | pastas vazias e a espera | rodar de novo | por leitura |
| 1, âncora `.novo` | `.novo` e a espera | apagar `<estado>/deps/<chave>.manifesto.novo` e rodar de novo | sim: promove |
| 2, rename da espera | `.novo` e `<casa>/deps/<chave>` sem âncora | apagar os dois; a próxima cópia com `--instalar` cria a espera, e o `--selar` a promove | sim: promove |
| 3, rename da âncora | modelo e âncora válidos, sem `.uso` | nada; o modelo é usado. O P4 tem de tratar a falta da `.uso` | sim: a cópia usa o modelo |

- **Volta (rollback).** Reverter o PR só para promoções novas. Para tirar um modelo de uso: (1) apagar `<estado>/deps/<chave>.manifesto`, que já basta para toda cópia nova instalar a própria; (2) apagar `<casa>/deps/<chave>` e `<estado>/deps/<chave>.uso`, sem o que a chave não ganha espera nova. Cópia já criada tem clone próprio e não é afetada. Ensaiado em pasta temporária: com o modelo, depois só o passo 1, depois os dois; os três resultados como descrito. Não há migração de dado.
- **Falha no passo 3 ou na `.uso`** (erro do sistema, não morte; visto por leitura, não provocado): sairia `recusada` com a espera já movida. A pasta de âncoras não é gravável pelo sandbox e o efeito é o das linhas 2 ou 3 da tabela; não abro achado.
- **Ferramentas e provas.** CI do head (run 51055731062, tentativa 1, `headSha` 32fb100f): suíte 1 a 10, instalação, bateria, mutação das specs do diff e catraca verdes; pendente só `bateria (espera parecer)`. Local: `tests.test_forge_copia_deps`, 77 testes, OK; sonda própria das mortes e da volta, 3 testes, OK. Os mutantes ficaram por conta do CI. `actionlint` e `docker build` não se aplicam ao diff.

## Custo e rollback
Sem job, imagem, dependência ou serviço novo (`R-CUSTO`). Disco: a promoção é um rename, não duplica; modelos e esperas recusadas se acumulam até o P4, por isso o P4 vem antes do P3. A volta está nos Detalhes.

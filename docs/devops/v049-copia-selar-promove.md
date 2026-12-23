---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: 44252642dc137e159347ff9829a9f3799c3d8305
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Review de devops: v049 (PR 1658, P2c da cópia leve: `forge-copia deps --selar` promove a espera; revalidação da volta 2, E1.3369)

- ci: 44252642dc137e159347ff9829a9f3799c3d8305 verde

## Achados
- A1 (recomendado) bin/forge-copia:841 · morte antes do rename da âncora prende a chave até o P4: após o passo 1 sai "ilegível (FileExistsError)"; após o 2 o selar cala e a cópia diz "já tem modelo ou âncora". Cortado para um segundo PR (corpo do PR); retomada nos Detalhes.

## Detalhes
Aprovado. Revalidação só do delta `f3c25206f..62c752dbd` fora dos pareceres. O diff não toca `.github/`, Dockerfile, compose nem IaC; não afrouxa a base: o caminho de promoção é novo.

- **Citação pela cópia usada (`sem_explicacao`).** A busca sobe da pasta de quem cita até o topo e para na primeira entrada do lockfile. Em relação à volta 1 aceita mais um caso, a entrada do topo que todos os citantes sombreiam com cópia aninhada; a aninhada ausente segue recusando (testes t11 a t13).
- **Arquivo de conferência (`conferir_espera`).** A entrada da lista tem de ser arquivo, além do sha256. Só acrescenta recusa.
- **Operação.** Não muda onde roda, o rc, a trava nem a ordem da promoção. O resto do parecer anterior (tabela por passo, rodar fora do sandbox, P4 antes do P3) segue valendo, e a volta também: apagar, nesta ordem, a âncora, o modelo e a marca da chave (corpo do PR).
- **Retomada do A1** (fora do sandbox, sem outra limpeza, só a chave citada): morte após o passo 1, apagar `<estado>/deps/<chave>.manifesto.novo`; após o passo 2, apagar a `.novo` e `<casa>/deps/<chave>`. A próxima cópia com `--instalar` recria a espera.
- **CI.** No `62c752dbd` o vermelho era a suíte parte 3 (`NeutralidadeDoNucleo`), causado por uma palavra deste parecer, não pelo código. O `44252642d` difere dele só nessa linha deste arquivo e é o commit revisado aqui: run 51101772452 com a suíte (10 partes) e a mutação do diff verdes; vermelhos só `bateria (pareceres)` e `bateria`, que esperam os pareceres.
- **Provas locais** no `62c752dbd`: `tests.test_forge_copia_deps`, 93 testes, OK. `actionlint` e `docker build` não se aplicam ao diff.

## Custo e rollback
Sem job, imagem, dependência ou serviço novo (`R-CUSTO`). Disco: a promoção é um rename; esperas recusadas ocupam disco e a chave até o P4. A volta está nos Detalhes e no corpo do PR.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro-2
commit: f0df83159c510e5d1d4d69c88c179fabe4fbf5c6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v049, os comandos de atualizar deixam os submódulos como estão (PR 1756, E1.3967)

- ci: f0df83159c510e5d1d4d69c88c179fabe4fbf5c6 verde

## Achados
- A1 (recomendado) bin/forge-voltar-versao:77 · é o A9 do PR 1738, reproduzido lá em código idêntico: com checkout esparso ligado depois da atualização e um arquivo restaurado fora dele, o git add por nome sai 1 e a volta não conclui. Passar `--sparse` ao git add resolve.

## Parecer
Aprovado, com uma recomendação que não bloqueia. O conteúdo é o do PR 1738, já aprovado, refeito a partir da develop em dois commits, sem junção interna.

afrouxamento real: não. Comparado com a develop, o `forge voltar-versao` passa a aceitar uma só pendência que recusava, a do submódulo registrado que está apenas em outro commit, e não toca na pasta dele. As outras pendências seguem recusadas, e a falha de leitura do git agora para o comando. Nenhum teste, limiar ou mutante saiu.

## Perguntas do pedido de revisão
**1. Os diffs são iguais, fora o que o autor declara?** Sim. Comparei arquivo a arquivo `f0b87856..13717b14d` (PR 1738) com `2ebde302d..f0df83159` (este):
- 19 dos 20 arquivos em comum têm o mesmo diff. Nos outros cinco arquivos de `bin/`, a base também não mudou, então o conteúdo final é idêntico.
- `bin/forge-testes` tem as mesmas linhas acrescentadas e removidas; mudam a posição e a vizinhança.
- O fragmento novo do changelog mudou de nome, com o conteúdo idêntico (mesmo hash).
- Do 1738 só ficaram de fora os dois pareceres.

**2. O mapa em `bin/forge-testes` está certo com as regras que a develop ganhou?** Sim. As regras novas da develop continuam lá, e nenhuma captura antes os arquivos deste PR. `--listar`, rodado para cada um dos cinco arquivos de atualização, inclui o `test_atualizar_grava_git_neutro`. Os 27 testes da classe `Mapa` passaram.

**3. As recomendações A8 e A9 do 1738 seguem não bloqueantes?** Sim, as duas. O código delas não mudou, por isso não refiz as sondas.
- **A9** é o A1 acima. Só aparece se a pessoa restringe o checkout entre a atualização e a volta. Nada se perde, a mensagem diz a verdade e o ponto de retorno continua disponível.
- **A8** está no parecer de segurança deste PR. O arquivo marcado fica fora do registro sem aviso, como já acontecia na base; concordo e não o repito.

**4. A descrição do PR bate com o diff?** Sim, com um deslize de contagem: ela diz que o mapa leva "os quatro arquivos" ao teste novo, e são cinco (`forge-atualizar`, `forge-upgrade`, `forge-voltar-versao`, `forge_versoes.py` e `forge_sempre_atual.py`). Corrige-se no texto do PR, sem commit. Conferi e batem: as 146 linhas em `bin/`, os 45 mutantes novos e a divisão por arquivo, os cinco mutantes antigos que só acompanham a linha mudada, e os riscos e limites declarados.

## O que foi conferido
- CI do commit revisado, lido pelos checks dele: 32 com sucesso e 5 pulados, que são os jobs do push na develop e a cobertura informativa. Suíte verde nas 10 partes e mutação verde nas dez specs do diff.
- Rodados aqui: `tests.test_atualizar_grava_git_neutro`, 28 testes, e `tests.test_testes_tocados.Mapa`, 27 testes, todos verdes. A mutação não rodou aqui.
- Develop de hoje (`26f5673e6`): a junção simulada sai sem conflito, e o que entrou depois da base não toca nos arquivos de `bin/` deste PR.
- Tamanho: 146 linhas em `bin/`, dentro do teto.
- Segurança: parecer próprio do `security-engineer`, aprovado neste mesmo commit.

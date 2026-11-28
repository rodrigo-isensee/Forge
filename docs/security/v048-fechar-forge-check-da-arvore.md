---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 6037cc12839f35df2152cb628472413986cd087f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (FECHAR-USA-FORGE-CHECK-DA-ARVORE, E14.110)

1ª rodada completa no head 6037cc12 (base 0885e4f8). Diff lido inteiro: `bin/forge-fechar` (+4), `tests/test_fechar_check_da_arvore.py`, `tests/mutantes/v048-fechar-forge-check-da-arvore.json`, fragmento do changelog. Requisito do brief: o forge-check escolhido é sempre o da mesma árvore do script (sem PATH, sem variável, sem link de fora quando o ao lado existe); arquivo não executável ou pasta não vale.

Gatilhos: controle do fluxo de merge (o portão de pareceres do passo 1 do `forge-fechar`), escolha de executável por caminho em `bin/`.

- ci: 6037cc12839f35df2152cb628472413986cd087f pendente (suíte partes 1-5 em andamento na leitura; bateria, catraca e instalação passaram). O parecer não afirma CI verde.

## Achados
- A1 (bloqueante) bin/forge-fechar:261 · o forge-check ao lado é aceito sem conferir o blob contra origin/develop:bin/forge-check, como o forge-fechar já faz (:375); cópia alterada sem commit no clone fechar-develop (gravável pelo agente) decide o passo 1; antes vinha do cache do plugin, protegido. explorável: S1
- A2 (bloqueante) bin/forge-fechar:245 · `eu` resolve a pasta com pwd -P mas não o link do próprio script: forge-fechar chamado por link de outra pasta usa o forge-check dessa pasta (outra árvore), e a conferência de blob (:375) passa porque segue o link. explorável: S2
- A3 (bloqueante) bin/forge-fechar:261 · forge-check ao lado que é link para fora da árvore é aceito (-f e -x seguem o link) e a linha `forge-check usado:` (:470) grava o caminho do link, não o alvo: o log não diz qual binário decidiu. explorável: S3
- A4 (recomendado) tests/test_fechar_check_da_arvore.py:85 · faltam casos: FORGE_CHECK sem FORGE_FECHAR_TESTE ignorado com o ao lado presente (sonda passou, sem teste) e ao lado como link quebrado (cai no PATH); um teste por sonda S1-S3 quando corrigidos.

## Sondas
- S1 · ao lado bin/forge-check trocado por script que anota "ao-lado-adulterado" (sem commit), forge-fechar fora do modo de teste · espera: recusa antes do passo 1 (blob difere da origin/develop) · obtido: passo 1 rodou com ele (marcas ['ao-lado-adulterado'])
- S2 · outra/forge-fechar link para fab/bin/forge-fechar, outra/forge-check e fab/bin/forge-check executáveis, rodar outra/forge-fechar · espera: usa fab/bin/forge-check (a árvore do script) · obtido: usou outra/forge-check (marcas ['da-pasta-do-link'])
- S3 · fab/bin/forge-check link para fora/forge-check executável · espera: recusa ou cai no PATH, log com o alvo · obtido: usou o de fora (marcas ['link-de-fora']), log `forge-check usado: .../fab/bin/forge-check`

## Detalhe dos achados
Sondas rodadas com uma subclasse de `CheckDaArvore` (mesmo ambiente: repositório temporário, `gh` falso, cópia do forge-fechar comitada na develop do projeto, sem `FORGE_FECHAR_TESTE`), fora da árvore revisada. Também conferido: `FORGE_CHECK` apontando outro binário sem o modo de teste é ignorado e o ao lado vale; link quebrado no ao lado cai no PATH. Os 5 testes novos passam e os 3 mutantes (FCA-M1..M3) morrem. O `forge-mutante --cobertura --base origin/develop` imprime `não coberto: bin/forge-fechar` com rc 0: a condição sem mutante é o `||` da linha 470 (o `printf` quando o check não está no PATH), que só muda o texto do log; não é portão nem achado.

**A1.** Evidência: `bin/forge-fechar:261` aceita `${eu%/*}/forge-check` só por `-f`/`-x`; `copia_da_develop` (:368-377) confere o blob do forge-fechar e nada do forge-check. Caminho: o agente que fecha (ou um clone sujo) roda `~/.forge-contrib/wt/fechar-develop/bin/forge-fechar`, que passa a conferência de blob; o `bin/forge-check` ao lado, alterado na árvore de trabalho (área gravável pelo agente no sandbox), responde 0 ao `forge-check pr` do passo 1 (:1856) e o PR segue ao merge sem os pareceres. Antes, o binário vinha do PATH, o do cache do plugin, que o sandbox nega à escrita (o atalho por PATH continua existindo quando o ao lado falta, e é anterior a este PR). Severidade: alta (portão de merge contornável por arquivo local, R-CONFORMIDADE). Correção mínima: fora do modo de teste, com o ao lado escolhido, exigir `git hash-object --no-filters -- <ao lado>` igual a `git rev-parse refs/remotes/origin/develop:bin/forge-check` (a mesma busca que `copia_da_develop` já faz), senão `die` com "nada foi feito"; teste com o ao lado diferente do comitado. Esforço: P. Dono: tech-lead (autor).

**A2.** Evidência: `bin/forge-fechar:245` monta `eu` com `pwd -P` da pasta de `BASH_SOURCE` mais o `basename`, sem resolver o link do arquivo. Caminho: forge-fechar ligado por link em pasta do PATH do usuário onde há outro forge-check (versão instalada antiga): a escolha cai nele, que é o defeito de versão que este PR corrige, e o requisito "mesma árvore" falha. Severidade: média. Correção mínima: resolver o próprio script antes de `eu` (laço `readlink` até o arquivo real, portável sem `-f`), e usar a pasta resolvida para o forge-check; teste com o forge-fechar chamado por link. Esforço: P. Dono: tech-lead.

**A3.** Evidência: `bin/forge-fechar:261` (`-f`/`-x` seguem link) e `:470` (`command -v` de caminho absoluto devolve o próprio caminho). Caminho: `bin/forge-check` virando link (na árvore de trabalho ou por commit) faz o portão rodar um binário de fora da árvore, e o log aponta o link. Severidade: média. Correção mínima: recusar o ao lado com `[ -L ]` (cai no PATH ou `die`, a escolher pelo autor, e o teste fixa) e, com A1, a conferência de blob cobre o conteúdo. Esforço: P. Dono: tech-lead.

**A4.** Recomendado: cobrir em teste o que as sondas mostraram correto (variável ignorada fora do teste, link quebrado) e um teste por S1-S3 depois da correção, com mutante para cada nova condição.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sondas locais em repositório temporário; nenhuma ferramenta externa necessária para o diff (shell e testes); `gitleaks` não rodado: o diff não traz credencial nem configuração.

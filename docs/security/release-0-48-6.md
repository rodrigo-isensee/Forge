---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.6
branch: melhoria/v048-marca-0486
commit: effbe75d29bb8ba98279fafc4902830b759f2b82
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: release-0.48.6 (E2.4, marca no PR 1118 e leva inteira contra a main)

1.ª rodada. A marca é 320346ff..effbe75d e a leva é origin/main..effbe75d: 21 PRs, 168 arquivos e 209 commits. Revisor: security-engineer, que não é o autor.

- ci: effbe75d29bb8ba98279fafc4902830b759f2b82 verde

## Gatilhos
Gatilhos: controles do Forge na leva (`tests/catraca.py`, `hooks/conformidade.py`, `hooks/agentes.py`, `bin/forge_tamanho.py`, `bin/forge-fechar`, `bin/forge-check`, `bin/forge-doutor`, `scripts/promover-homolog.py`), o modelo de workflow dos projetos (`templates/projeto/.github/workflows/ci.yml`), o envio local dos projetos (`stacks/*/pronto.md`) e invariante removido (R-WIP).

## O que foi conferido
- **Marca (PR 1118):** muda só os dois manifestos (0.48.5 para 0.48.6), a seção 0.48.6 do `CHANGELOG.md` e os 21 fragmentos apagados de `changelog.d/`, onde sobra só o `README.md`. Não toca código nem workflow. CI do Revisar-sha: run 46737661050 (`pull_request`, headSha effbe75d), com `success`. `gh pr checks 1118` dá pass em tudo, menos em `bateria (espera parecer)`, que espera os pareceres.
- **Cobertura da leva:** cada um dos 21 PRs tem parecer de segurança `aprovado` em `docs/security/v048-*.md`, com `ci:` verde. Em 14 deles, nada fora de `docs/{reviews,qa,security,devops}/` mudou entre o `commit:` do parecer e o head mesclado. Nos outros 7 (#1095, #1098, #1075, #1104, #1094, #1113, #1115), depois do parecer entra só um commit, que é um merge da develop. Nele, cada arquivo de fora de `docs/` tem o blob do 2.º pai, ou seja, veio da develop. As exceções são os fragmentos apagados pela marca anterior e, no #1094, `tests/config.json` e `tests/test_forge.py`, que juntam o invariante e o teste do próprio PR com a develop. Nenhum commit que não seja merge muda código depois do parecer.
- **Tabela das regras afrouxadas (corpo do PR 1118):** pelo `gh pr view`, os PRs com o rótulo `afrouxa-regra` são exatamente os 8 da tabela: #1098, #1101, #1102, #1105, #1108, #1109, #1113 e #1116. Os outros 13 não têm o rótulo. As duas decisões citadas existem em `docs/pedidos/v048.md`: DECISÃO DO DONO 2026-11-28 07:56 (R-WIP) e 2026-11-30 07:04 (catraca do dia a dia). Em `tests/config.json`, só sai o trecho "as tarefas pesadas uma por vez" (#1105). A outra linha com `-` é uma vírgula: o invariante "a `security-engineer` entrega os ataques..." segue no arquivo e na skill.
- **Catraca que dispensa o rótulo (#1101):** a dispensa vale só para a violação "mudança em" de `DIA_A_DIA` (`tests/catraca.py:1352`) e tem três condições. A 1.ª é que o diff não afrouxe (`:1390`): mesmo blob do head revisado, nenhum import ou nome de `DINAMICOS` a mais e nenhuma fixture nova que libere. A 2.ª é o status `parecer-seguranca` da conta aceita com `afrouxa: não` (`:1433`). A 3.ª é a falha fechada em qualquer exceção (`:1459`). Rodei a suíte de abuso `tests.test_catraca_so_quando_afrouxa` no head: 26 testes, OK. Simulei a catraca contra a main sem rótulo (`tests/catraca.py --modo regras --base origin/main --head HEAD`, eventos vazios): ela segue pedindo o rótulo para `hooks/conformidade.py`, `bin/forge_tamanho.py`, `bin/forge-check` e `tests/catraca.py`, para o invariante do R-WIP e para 5 testes de valor esperado trocado. Sem parecer publicado, nada se dispensa.
- **Objetos vazios só pelo dono (#1108):** o hook continua barrando o agente em `.git/objects/` e só troca o texto da recusa (`hooks/conformidade.py:1116`, `:1915`). O conserto fica em `bin/forge-doutor:336`: aceita só arquivo regular de 0 byte, sem seguir link, e relê o arquivo antes de apagar (`:324`). Fora do Claude, pede um "s" próprio. Dentro do Claude, só avisa (`:344`). `dentro_do_claude` agora conta o `bwrap` como dentro (`bin/forge_versoes.py:551`, `:554`), o que falha para o lado seguro. `tests.test_doutor_objetos_vazios` passou.
- **Binário no teto (#1113):** o arquivo de código sem contagem no numstat vale `LINHAS_SEM_CONTAGEM`, que fica acima do teto (`bin/forge_tamanho.py:12`, `:34`). Isso endurece a regra: o binário, ou o texto marcado `-diff`, deixa de passar com 0 linha. `tests.test_forge_tamanho` passou.
- **Fechamento que lê os pareceres da release (#1109):** `commits_dos_pareceres` extrai só sha40 do frontmatter (`bin/forge-fechar:775`). `buscar_pelos_prs` busca só os `refs/pull/<n>/head` cujo sha está nessa lista, sem ref nova nem FETCH_HEAD (`:782`). Em falha, só avisa, e o `promovivel` continua conferindo tudo. A função `git` neutra (#1095, `:118-158`) tira fsmonitor, ganchos de leitura e filtros, e mantém os ganchos do envio (R-VERIFY).
- **Pronto rápido que falha fechado (#1114):** o comando roda por `bash -c` (`templates/projeto/.githooks/pre-push.local:19`), e o `set -e` abre a linha. Quando a lista do git falha, o comando sai com erro em vez de passar, e cada nome chega com o prefixo `./`. `tests.test_prepush_k152` passou (21 testes).
- **Preview por PR (#1115):** o artefato vem desligado por padrão e roda só em `pull_request` do próprio repositório, nunca de fork, sem `pull_request_target`. A ação está fixada por SHA, a pasta e o teto vêm por `env` e não por `run`, e a retenção é de 2 dias (`templates/projeto/.github/workflows/ci.yml:76-98`). O workflow do próprio Forge (`.github/`) não muda na leva.
- **Varredura de segredos:** procurei por padrão nas linhas acrescentadas da leva (token do GitHub, chave de nuvem, chave privada, token de chat) e não achei nada.

## Detalhe dos achados
Sem achado novo. A A3 do #1114 (`stacks/node-react/pronto.md:7`: um nome de arquivo com espaço seguido de `-` ainda vira opção) segue aberta como `não explorável` e já tem dono no parecer `docs/security/v048-pronto-falha-fechado.md`. Para o PR `homolog` para a `main`: a catraca da main pede o rótulo do dono também por 5 testes de valor esperado trocado, do pronto rápido só nos mudados (#1106 e #1114, DECISÃO DO DONO 2026-11-28 07:56). Esses dois PRs não têm o rótulo, então vale citá-los na tabela das regras afrouxadas daquele PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O PR da `main` continua precisando do rótulo `afrouxa-regra` do dono (R-CONFORMIDADE). Ferramentas usadas: git, `gh`, `tests/catraca.py` em simulação, as suítes de abuso citadas e leitura estática. Ficaram fora do PATH, como lacuna registrada: o varredor de segredos dedicado, o auditor de dependências, o SAST e os analisadores de workflow.

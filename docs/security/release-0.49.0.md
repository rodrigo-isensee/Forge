---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.0
branch: melhoria/v049-release-0490
commit: 7d0f2660dd60460e2dee6267190198d778d026bd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: release-0.49.0 (PR 1225, marca da 0.49.0 e leva contra a main, E1.508)

Escopo: `ba53eebf..7d0f2660`, do merge-base com a main até o Revisar-sha. São 135 arquivos, 20 itens juntados por PR e a marca. A main só andou por merges da homolog, com a árvore igual à do merge-base (`git diff ba53eeb origin/main` vazio). Depois do Revisar-sha a branch só recebeu os pareceres de QA (db2b8286), review (cec59170) e devops (278049cc), todos em docs/: nada no domínio.

Gatilhos: controles do Forge (catraca, workflow catraca.yml, forge-check entrega e parecer agregar, forge-fechar passos 2b e 6, forge_pareceres publicar, forge-copia limpar, forge-mutante semáforo), credencial (GH_TOKEN) na orientação ao dono.

## Resumo
Aprovado. Cada um dos 20 itens tem um parecer de segurança `aprovado` em docs/security/<branch>.md. Para cada item, a árvore de (develop antes do merge + commit revisado), feita com `git merge-tree`, é igual à do merge real fora de docs/. Única diferença: tests/test_forge_fechar.py no PR 1212 (edbb5701), que só acrescenta uma asserção e move o `__main__`, e aperta o teste. A marca (7d0f2660) só toca a versão (0.48.9 → 0.49.0, nos dois plugin.json), o CHANGELOG e os 20 fragmentos que ela apaga: nada no domínio.

Nenhuma regra com ID afrouxa sem o motivo. A leva não muda docs/regras/, tests/config.json (invariantes), hooks/ nem .githooks/. Os 9 PRs com o rótulo `afrouxa-regra` do dono (1198, 1202, 1204, 1205, 1211, 1213, 1214, 1216, 1221) o levam por tocarem arquivo protegido da catraca. O parecer de cada um registra `Afrouxa: não`, salvo dois:
- 1221: afrouxa só o forge-abrir-pr, até o que o `forge-check entrega` já aceita, com o motivo no parecer do item;
- 1198: a medida de teste afrouxado na volta (R-CONFORMIDADE) passa a usar a base mesclada; motivo I-007, e a S1 da rodada 1 foi fechada.

## Controles mudados na leva (estado lido)
- .github/workflows/catraca.yml:114: o agregador exige que a conferência seja da mesma tentativa (`run_attempt`). Reexecutar só o agregador não repõe mais o verde velho. Aperta. O aviso da espera (linha do `case failure|cancelled`) só informa e não muda a decisão.
- bin/forge_pareceres.py:18: o `origin` em `http://` deixa de ser aceito. Em :157 e :365, os POST de status e comentário vão pela tupla (host, dono, repo) conferida do `origin`, nunca pelo `{owner}/{repo}` que o `gh` resolve pelo `GH_REPO` ou pelo diretório. A leitura do `origin` passa pelo `git_lido`, sem GIT_* herdado. Fecha os cortes R2, R3 e R4 do G2. Aperta.
- tests/catraca.py:872: a volta mede o valor trocado contra a versão aprovada mesclada com a base, com `--attr-source` na árvore vazia (o .gitattributes do head não escolhe o driver). Conflito, erro ou git sem a opção recuam à medida estrita. A troca do autor depois da aprovação continua barrada: só sai o valor que a base trocou. Em :2645, só a mensagem da espera muda: o rótulo anterior ao head continua sem valer.
- bin/forge-check:3833 e :3888: o anexo `arquivos:` do brief do portão. Ele isenta só um arquivo numa subpasta da pasta do tipo do portão, fora de aceites e de bugs do QA, declarado na linha `arquivos:` de um brief selado do papel. Todo commit que o muda tem de ser sem merge, trazer o parecer da raiz e só mudar o declarado. O git que falha não isenta. Em :4226, a spec de mutante herdada da base pelo `ls-remote` sai do conjunto da entrega; sem rede, nada sai (falha fechada). Em :4657, o agregar grava pela tupla conferida.
- bin/forge-fechar:1293 e :1312: depois do `pr ready`, o script espera a catraca da rodada nova em completed/success e depois `mergeStateStatus` igual a CLEAN, com o head igual ao conferido. Ele relê o PR e a base logo antes do merge (:2512 e as duas linhas seguintes). O merge segue preso ao head (`--match-head-commit`, provado em tests/test_fechar_rascunho.py), e todo estado fora do esperado para sem merge. Em :1429 e :2056, o --dry-run para no 2b e na cópia da própria branch como a rodada real: só leitura do gh e falha fechada.
- bin/forge-copia:298: só o `.pyc` ignorado dentro de `__pycache__` deixa de segurar o limpar do clone. Outro ignorado, mudança, stash ou commit fora da origem seguram como antes. Com `-z`, a segunda metade de uma renomeação vira entrada não vazia e segura a cópia (conservador).
- bin/forge-mutante:1289: sem a vez do semáforo e com a máquina acima do teto do hook `pesado`, a rodada não começa (saída 2). Antes ela seguia. Os módulos vêm da pasta do próprio plugin (`Path(__file__)`), não da árvore sob teste.
- scripts/promover-homolog.py:224: o 1c roda as quatro conferências e conta cada `parar`. Qualquer falha dá rc 1, e exceção que não seja `SystemExit` propaga com saída diferente de 0. Nenhum caminho sai com 0 depois de uma falha.
- bin/forge-contador:61, scripts/suite-paralela.py:71 e scripts/suite-partes.py: só aviso no stderr e o número de processos pela folga do cgroup. Fora de controle de segurança.
- Orientação do GH_TOKEN (README.md:37 e :47, scripts/preparar-estacao.sh:857, skills/falar-com-o-dono/nao-trava.md, templates/projeto/CLAUDE.md): `export GH_TOKEN="$(gh auth token)"` com o `gh` logado na conta do bot, papel Write e sem Admin (ADR 0009). O texto não ensina a pegar token de mais poder nem toca no `denyRead` de `~/.config/gh`. A linha do preparar-estacao fica num heredoc `<<'FIM'`, então nada se expande. O cartão do parecer do item (os três avisos de scripts/jarvis-forge sem a frase da conta do bot, G1.2) segue aberto, fora deste portão.

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: 7d0f2660dd60460e2dee6267190198d778d026bd verde via 7d0f2660dd60460e2dee6267190198d778d026bd

CI do Revisar-sha 7d0f2660 (check-runs lidos pela API): suíte 10/10, bateria (python 3.14, passos, pareceres, verificações longas), catraca e catraca (conferência), instalação e teto de pulados em success; os de push na develop, skipped. Ferramentas no PATH: só o shellcheck, que o CI já roda. Faltam o varredor de segredos, os linters de workflow, o SAST e o auditor de dependências: é lacuna registrada, nada foi instalado (R-CUSTO). A leva não traz valor de credencial, só texto de orientação. Nada rodou aqui além da leitura do diff, do git (`merge-tree` por item) e da API de leitura. Por ordem do brief, nenhuma suíte nem mutante.

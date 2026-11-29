# Triagem das branches velhas que ficaram na limpeza de 29/11

Pedido v048, etapa E14.307 (agile-coach). Só leitura: nenhuma branch apagada, nenhum PR aberto. Complementa `docs/engineering/limpeza-branches-2911.md` (E14.297, branch `melhoria/v048-limpeza-branches-2911`) e a triagem de 28/11 (E12.1, `docs/kanban/triagem-branches-2811.md`, pasta de controle).

## Como foi medido (`medido`, cada comando é repetível)
- Base: `origin/develop` = `1bc336800b4f` (29/11), em cópia própria; `git fetch origin` antes.
- À frente e merge: `git rev-list --count origin/develop..origin/<branch>` e `git merge-tree --write-tree origin/develop origin/<branch>` (limpo ou conflito; árvore igual à da develop = contida).
- O que tem a mais: `git diff <merge-base> origin/<branch>`; por arquivo fora de `docs/{reviews,qa,security}`, as linhas acrescentadas que já existem no mesmo arquivo da develop (`git show origin/develop:<arquivo>`). Porcentagem baixa com arquivo ausente na develop = não entrou.
- Outro caminho: título dos PRs (`gh pr list --state all`, 1000 PRs lidos; número de PR que falte na lista pode virar "sem PR" por engano) e `git log origin/develop --grep`; rulesets por `gh api repos/<dono>/Forge/rulesets`.
- Não medido nesta rodada: as fixtures das 3 branches de trava por grafia e das 2 de falso positivo contra a develop de hoje (os números vêm da E12.1, de 28/11).

## Contagem
- 42 branches triadas: 11 de PR mesclado com commit a mais, 31 sem PR mesclado (28 sem PR, 2 com PR fechado, `promocao/0.47.2` com PR fechado e 0 commits à frente). O brief diz 37 (26 + 11): a lista de padrões dele dá 41 em `v0479-*`, `v0480-*`, `v0481-*`, `v047-*` e nomes avulsos; a 42ª é `v0475-ruleset-tags`, que o padrão `v047-*` não pega e a E12.1 já tinha na lista.
- **Recomendação: apagar 21, virar cartão 21, manter 0.**
- "Manter" ficou em 0: toda branch que tem algo que a develop não tem precisa de dono e prazo, ou vira cartão; esperar sem cartão é o que as deixou 2 a 3 semanas paradas.
- Fora da triagem: `melhoria/v048-*` com PR aberto ou da leva de hoje (trabalho em curso), e as branches que a limpeza de 29/11 já apagou.

## Regras da leitura
- "Apagar" quer dizer: nada a mais que valha, ou o que vale já entrou; a ação é do `tech-lead` com `git ls-remote` do head antes de `git push origin --delete`, uma por vez, e a autorização do dono (a ordem do dono de 29/11 cobre branch de PR mesclado, não as sem PR).
- "Virar cartão" quer dizer: tem código, teste ou decisão que a develop não tem; o Jarvis cria o cartão e a branch fica até o cartão fechar. Cada cartão traz o estado dos pareceres, o teto de 150 linhas e o conflito.

### Apagar (21)

| Branch | Head | À frente | PR | Merge | O que tem a mais | Já entrou por outro caminho? |
|---|---|---|---|---|---|---|
| `forge-pesado-m12` | `bfbd2592` | 1 | #499 mesclado | limpo | 1 parecer de QA pós-merge | igual ao da develop (`forge-check vazio` sim, merge-tree sem diferença) |
| `marca-0.47.19` | `cfc7bd6d` | 4 | #905 mesclado | conflito | 3 pareceres de segurança pós-merge da marca e da release 0.47.19; 1 linha de versão (plugin.json) | código no #905; os pareceres são histórico sem código; a versão está velha |
| `v0457-e3cfg` | `ca41aab3` | 10 | #531 mesclado | conflito | parecer pós-merge e reescrita de história | 27 de 27 linhas de código na develop |
| `v047-h4-atualiza-branch` | `5dcab8df` | 14 | #633 mesclado | conflito | pareceres pós-merge; 1 linha de `bin/forge-fechar` | 98% das linhas na develop; a linha sobrante foi reescrita depois |
| `v0476-mp2-mp4` | `5895657f` | 32 | #655 mesclado | conflito | pareceres pós-merge; trechos do `--maquina` do `forge-status` e de `hooks/_maquina.py` | 97% na develop; `--maquina` existe em `bin/forge-status` |
| `v0479-conformidade-sessao-forge` | `2b3aa8cc` | 56 | #742 mesclado | conflito | pareceres pós-merge; 8 linhas de `hooks/conformidade.py` de antes da reescrita | 99% na develop (#742) |
| `v0480-placar-prometido` | `d315213e` | 6 | #798 mesclado | conflito | regravação do parecer de QA; 2 linhas de `bin/forge-placar` | develop tem o `PROMETIDO` com teto de dígitos (versão melhor) |
| `v0480-vigia-trava-critica` | `c7c40a5f` | 11 | #853 mesclado | conflito | correção do formato do A1 do QA; 5 linhas de `_comum.py` | `prazo_vencido` está na develop com a variante `marcado is False and corpos_pendentes` |
| `v0481-devcontainer-sem-gh` | `9f1aa3d5` | 11 | #926 mesclado | conflito | parecer de QA E35.9; 1 linha do `postStartCommand` | 99% na develop; o `postStartCommand` com `--single-branch` está lá |
| `v0481-hook-raiz-forge` | `444a601a` | 32 | #930 mesclado | limpo | pareceres e testes pós-merge (nenhuma linha de código fora da develop) | 100% na develop; o merge-tree só acrescenta o fragmento do changelog |
| `r-teto-suite-morta` | `f5f153e1` | 2 | sem PR | limpo | mutante do desenho e fragmento | teste e correção na develop (`8ae3df99`); falta só `tests/mutantes/r-teto-suite-morta.json` |
| `v047-teste-teto-carga` | `d7900469` | 1 | sem PR | conflito | troca do teto de 15 s por `segurador.poll()` em `test_pre_push_afetados.py` | já na develop: o `assertLess(...,15)` não existe mais |
| `v0479-comando-pronto-resto` | `69b2c4e2` | 2 | sem PR | conflito | mutantes do comando pronto e 8 linhas de texto das skills | #826 (v0478 E138.2); faltam só `tests/mutantes/v0479-comando-pronto-resto.json` e frases de texto |
| `v0480-prepush-envio-local` | `ff3e81da` | 1 | sem PR | limpo | 63+116 linhas de teste do patch ENVIO-LOCAL | substituída pelo #871 (ajuste único do pre-push); `tests/test_pre_push_leve.py` e `test_prepush_unico.py` estão na develop |
| `v0475-ruleset-tags` | `cfc83c67` | 8 | sem PR | limpo | `docs/devops/ruleset-tags-v.md` (138 linhas) e parecer de segurança | o ruleset `tags-v-imutaveis` está ativo (`gh api .../rulesets`, 29/11); o texto virou passo vencido |
| `v0480-ruleset-develop` | `e608f35e` | 1 | sem PR | limpo | `docs/devops/ruleset-develop-e-tags.md` (72 linhas, passos do dono) | o ruleset `develop-sem-envio-forcado-nem-apagar` está ativo (29/11): o passo do dono já foi feito |
| `v047-jargao-id-duas-letras` | `49ba5d52` | 12 | #966 closed | limpo | mutante e 3 pareceres | correção no #968 (v048 E13.25); `hooks/meta.py:174` já usa `R-[A-Z]{2,}`; o PR #966 está fechado |
| `v048-changelog-data-ascii` | `52ade93a` | 10 | sem PR | limpo | pareceres, mutantes e fragmentos | código e teste no #986 (E14.134) e #975; 182 de 182 linhas de código/teste na develop |
| `v048-mutante-conferir-spec-de-teste` | `6914365c` | 5 | sem PR | limpo | pareceres, mutantes e fragmentos | #985 (`--conferir` recusa spec de teste) e #981 (spec dividida); 110 de 110 linhas na develop |
| `v048-vermelho-pacote` | `da8d0a41` | 2 | #976 closed | limpo | parecer de QA e fragmento (PR #976 fechado) | #970 (E13.32) traz o `--vermelho` com módulo de pacote; 210 de 210 linhas na develop |
| `promocao/0.47.2` | `4068c807` | 0 | #609 closed | limpo | nada (0 commits à frente) | head igual ao do #609 (fechado); contida na develop |

### Virar cartão (21)

| Branch | Head | À frente | PR | Merge | O que tem a mais | Já entrou por outro caminho? |
|---|---|---|---|---|---|---|
| `v0481-g3-parte2` | `41d7c3aa` | 6 | #927 mesclado | conflito | `41d7c3aa`: docstring da `conferencia_do_head` (2 linhas, A1 da segurança do #927) | NÃO entrou: `bin/forge-check:1899-1901` da develop traz o texto antigo ("o hook e o `forge-fechar`") |
| `v0481-teste-idioma` | `114f046b` | 1 | sem PR | limpo | 3 linhas de teste: `LANG=C.UTF-8` no ambiente de `test_pre_push_trava.py` | não entrou; a develop só filtra o aviso de locale (`test_pre_push_trava.py:87-94`); sem parecer |
| `v0479-ae1-medida-afirmacao` | `d2a83789` | 8 | sem PR | conflito | conserto da medida de afirmação (`hooks/meta.py`, AE1.4): conta só fora de citação e código; 124 linhas | não entrou (5% das linhas); R e Q reprovaram no `f15b9b85`, o conserto não foi revalidado |
| `v0479-ae1-movimento-prova` | `d50440ab` | 11 | sem PR | conflito | prova do movimento do quadro (AE1.2), 940 linhas, 26 arquivos | não entrou (3%); reprovada nos três portões (regressão no `forge-fechar`); acima do teto: cortar |
| `v0479-adotar-vermelho` | `ff562dc7` | 8 | sem PR | conflito | adotar o teste vermelho de outro item (74 linhas de teste, texto de skill e do `qa-engineer`) | não entrou (1%); regra de processo: o dono confirma se ainda vale; R anterior à volta |
| `v0479-bp2-i1-conserto` | `2c9330e3` | 17 | sem PR | conflito | `forge-fechar --conserto`: libera a `develop` vermelha só para o conserto (1024 linhas com testes) | não entrou (6%); afrouxa regra: o dono confirma que a decisão vale; `develop` segue sem `--conserto` |
| `v0479-bp3-s1-atalho` | `636975d7` | 28 | sem PR | conflito | atalho durável da sessão (BP3 S1): `scripts/jarvis-comum.sh`, 974 linhas | não entrou (0%); acima do teto; BP3 desenhada em `docs/propostas/v0479-bp3-sessao-duravel.md` |
| `v0479-bp3-s4-retomada` | `452f2a03` | 20 | sem PR | conflito | `forge-check retomada` (BP3 S4), 826 linhas | não entrou (0%): `bin/forge_retomada.py` não existe na develop |
| `v0479-bp3-s6-textos` | `f13f2b4f` | 5 | sem PR | conflito | textos da sessão durável (BP3 S6), depende da S1 | não entrou (1%); R reprovou, a volta ficou pendente |
| `v0479-hook-propria-copia` | `5c7f40f1` | 11 | sem PR | conflito | hook `copia`: agente só escreve na própria cópia (E88), 1118 linhas | não entrou (0%): `hooks/copia.py` não existe; controle de ambiente; acima do teto: cortar |
| `v0479-pp1-aplicado-dono` | `8496ce5d` | 19 | sem PR | conflito | arquivo em vigor aplicado pelo dono só com o patch revisado idêntico (PP1, E52) | não entrou (4%): `patch_revisado_do_dono` não existe na develop (`isencao_do_dono` sim, sem ele) |
| `v0479-entrega-por-branch` | `476ae865` | 10 | sem PR | conflito | defeito: a entrega isenta de QA o `.md` de `hooks/` e `.github/` (E79, K-345) | não entrou (15%); R/Q/S aprovaram no `f39a94ed`; depende de `bin/forge-check` livre (C3/C4) |
| `v0479-prepush-falha-fechada` | `a18c8355` | 11 | sem PR | conflito | o pre-push do modelo deixa o envio passar se falta um utilitário (E82) | não entrou (0%); a correção é patch do dono em arquivo travado; R/Q/S ok no `653b4411` |
| `trava-modelo` | `30908cc1` | 11 | sem PR | conflito | falso positivo: cópias do modelo em `templates/projeto/` recusadas pela trava (E23.29), 1276 linhas com testes | não entrou (1%); conflito em `hooks/conformidade.py`; conferir se a develop ainda recusa as 5 fixtures `libera` |
| `mp1311-conformidade-destino` | `f7731de5` | 6 | sem PR | conflito | falso positivo: comando que só cita caminho protegido é recusado (mp1311 item 2), 697 linhas | não entrou (0%); sem parecer; mesmo teste de `libera` contra a develop |
| `v0480-g1-2-3` | `03635a60` | 14 | sem PR | conflito | só a G1.3 falta (classe T para item só de teste; sai a isenção M13, afrouxa); a G1.2 entrou pelo #812 | G1.2 na develop; G1.3 não (23%): recortar `37d6c82c` e a volta E122.6 |
| `v0481-f5-tamanho-2` | `6630024e` | 10 | sem PR | conflito | o `gh pr create` acima do teto recusa com o corte sugerido (F5.2), 503 linhas | não entrou (2%); a F5.1 entrou pelo #933; sem parecer |
| `v0481-f5-tamanho-3` | `fe6ae044` | 9 | sem PR | conflito | catraca reprova PR acima do teto (F5.3), empilhada sobre a F5.2 | não entrou (38%, a parte da F5.2 conta); depende da F5.2 |
| `v0480-seg-conformidade` | `9d888193` | 34 | sem PR | conflito | trava por grafia de comando em `hooks/conformidade.py` (E113), 4768 linhas, 173 arquivos | não entrou (0%); trava por grafia: ordem do dono de 28/11 (não ganha volta; proteção no ambiente); decisão do dono |
| `v0479-conformidade-til-link` | `a9e055f6` | 13 | sem PR | conflito | til em substituição e link por cópia na `conformidade` (E80), 2855 linhas | não entrou (0%); mesma ordem: trava por grafia; R e S reprovaram no `2acfe210`; decisão do dono |
| `v0479-heredoc-extglob` | `ee95c389` | 6 | sem PR | conflito | alvo de heredoc com curinga estendido e caixa trocada no hook `parecer` (E70) | não entrou (0%); trava por grafia; o ADR 0011 (gramática positiva) trata o extglob; decisão do dono |

## Cartões propostos, na ordem de valor (21)
1. **Decisão do dono, 3 branches** (`v0480-seg-conformidade`, `v0479-conformidade-til-link`, `v0479-heredoc-extglob`): trava por grafia em `hooks/conformidade.py` e `hooks/parecer.py`. A decisão técnica de 28/11 foi não voltar (ordem do dono: trava que lê grafia não ganha volta; a proteção real fica no ambiente). Falta o dono confirmar; confirmado, as 3 viram "apagar" (cerca de 7,8 mil linhas somadas, 0% delas na develop). Os números da E12.1 (169 comandos que a develop deixa passar) não foram repetidos aqui.
2. **Defeitos pequenos de merge limpo ou curto:** `v0481-g3-parte2` (docstring, 2 linhas), `v0481-teste-idioma` (3 linhas), `v0479-ae1-medida-afirmacao` (revalidar o conserto, 124 linhas).
3. **Falsos positivos da `conformidade`:** `trava-modelo` e `mp1311-conformidade-destino`: rodar as fixtures `libera` contra a develop; se a develop já as libera, apagar; senão, recortar só o conserto sobre a develop.
4. **Controle e processo:** `v0479-prepush-falha-fechada` (patch do dono), `v0479-entrega-por-branch` (depois de `bin/forge-check` livre), `v0479-pp1-aplicado-dono`, `v0479-hook-propria-copia` (cortar pelo teto), `v0479-adotar-vermelho` (dono confirma a regra), `v0479-bp2-i1-conserto` (afrouxa: dono confirma).
5. **BP3 sessão durável:** `v0479-bp3-s1-atalho`, `-s4-retomada`, `-s6-textos`: o dono decide se a BP3 segue; se sim, na ordem S1, S4, S6 e cortando pelo teto; se não, as 3 viram "apagar".
6. **Tamanho e G1:** `v0481-f5-tamanho-2` e `-3` (a 3 empilhada na 2) e `v0480-g1-2-3` (recortar só a G1.3, afrouxa).
7. **Movimento do quadro:** `v0479-ae1-movimento-prova` (reprovada nos três, acima do teto: cortar ou apagar).

## Melhoria vista
- Problema: a limpeza de PR mesclado só olha o head do PR; 11 branches tinham commit depois do merge (pareceres e uma docstring) e ficaram fora da develop sem ninguém pedir. Evidência: a tabela acima e a limpeza E14.297 (7 apagadas, 11 ficaram). A E12.1 já propôs recusar na limpeza a branch que andou depois do merge; o que falta é o pós-merge dos pareceres ir para a develop antes do merge (hoje 5 casos de parecer perdido, 1 de código).

## Heads das branches apagadas em 29/11
Decisão do dono de 29/11 (~07:50, Histórico do v048): apagadas sem cartão (E14.312). Head completo de cada uma, conferido no `git ls-remote` antes do `git push origin --delete`; o commit continua recuperável pelo SHA enquanto o GitHub o guardar.

| Branch | Head |
|---|---|
| `melhoria/v0479-adotar-vermelho` | `ff562dc7baa8a440e1893ffbd8e662f4fe3bd4ae` |
| `melhoria/v0479-ae1-medida-afirmacao` | `d2a8378939148b75400c8e05d8a414cbc7b5b790` |
| `melhoria/v0479-ae1-movimento-prova` | `d50440abb0c7133e86be0f6f85aeea08978b2d25` |
| `melhoria/v0479-bp2-i1-conserto` | `2c9330e35d84ce576550e545a72fce75f43dce99` |
| `melhoria/v0479-bp3-s1-atalho` | `636975d724da261b3bd09a79ab32438ac4f168c5` |
| `melhoria/v0479-bp3-s4-retomada` | `452f2a039100b9ffec7234df3543f574c4ffc92a` |
| `melhoria/v0479-bp3-s6-textos` | `f13f2b4f723a41394685433fa53b5d340cebd95c` |
| `melhoria/v0479-conformidade-til-link` | `a9e055f6e61f77de538bec84112bc590cebd0cc4` |
| `melhoria/v0479-heredoc-extglob` | `ee95c389420901af8c14f7f735a538ebf6d6c296` |
| `melhoria/v0479-pp1-aplicado-dono` | `8496ce5df3260e2511c8627545dcd14389c6e466` |
| `melhoria/v0480-g1-2-3` | `03635a60aecdab09f0b50d054a03688b26af1898` |
| `melhoria/v0480-seg-conformidade` | `9d888193bf234e00513e15d3405b3a88489a3068` |

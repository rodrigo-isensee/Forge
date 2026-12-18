---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-instala-versao
commit: 414fe0849d2d92527264cc0ec16c82a3ca9705d7
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049, PR 1587 (PR-2 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO), E1.2777

Gatilhos: codigo-executado-fora-do-sandbox (bin/forge_sempre_atual.py, chamado pelo atalho e pelo postStart), dependencia-externa (CLI `claude plugin`, tags do remoto), segredos-e-configuracao (`extraKnownMarketplaces`).

Escopo lido: o diff `549cf8cf..414fe084` inteiro (16 linhas de produção em `bin/forge_sempre_atual.py`, conferido pelo `--stat`; tamanho compatível com o PR-2), os testes novos, as duas specs de mutante e a edição do oráculo. Contra a lista de ataques E1.2746 (`staging/seg-versao-nao-trava/ataques.md`, PR-2).

**afrouxamento real: não.** O PR só acrescenta caminhos de falha (`falhou:sha`, `adiado:fonte-divergente`). A edição do oráculo (`tests/test_oraculo_sempre_atual.py`, assumida pelo QA em E1.2767) só faz o `claude` falso gravar e listar o `gitCommitSha` da tag, como a CLI real; nenhuma asserção mudou e as 59 do oráculo passam.

## Achados
- A1 (bloqueante) bin/forge_sempre_atual.py:658 · V2.4c pede `falhou:` com contenção, mas o commit divergente fica instalado (installPath trocado), a linha diz "segue na" versão velha, e a rodada seguinte dá `em_dia` e grava esse sha como última boa (S1, S2). A detecção some numa abertura.
- A2 (recomendado) bin/forge_sempre_atual.py:658 · não explorável: hoje `sha_da_tag` é sempre gravado antes deste ponto. Ainda assim `self.sha_da_tag and` abre a guarda quando falta o sha, e `test_sha_conferido_vazio_nao_barra_o_que_foi_instalado` (tests/test_sempre_atual.py:1491) fixa esse comportamento. O certo é falhar fechado.

## Sondas
- S1 · Dentro.cenario_atualiza (projeto em 0.47.0, tag 0.47.2); tag_na_main grava sha a*40; listar devolve sha b*40 para 0.47.2; rodada atalho · espera: falhou:sha e o escopo contido (não ativo, ou de volta) · obtido: falhou:sha; installed_plugins em 0.47.2 no cache; linha "segue na 0.47.0"
- S2 · segunda rodada atalho logo depois de S1, sem dublê de origem · espera: o sha recusado continua barrado · obtido: resultado em_dia e estado.bom do escopo = (0.47.2, b*40), o commit recusado vira a última boa

## Conferência contra a lista E1.2746 (PR-2)
- V2.1: o PR não toca hook nem o SessionStart. A recusa dentro do Claude é provada por `AberturaInstalaATag.test_dentro_do_claude_nao_instala` e pelo mutante na spec `tests/mutantes/v049-abertura-instala-versao.json` (guarda V2.1). Cumpre.
- V2.2: o código novo fica dentro de `atualizar`, depois da `ocupacao`. Prova: `test_ocupado_nao_instala_nada` e o mutante da guarda `agentes`. Cumpre.
- V2.3: a URL continua sendo a de `url_do_catalogo`. `test_cache_atras_poststart_deixa_a_maior_tag_no_cache` roda com `FORGE_REPO_URL` e `FORGE_PERMITE_LOCAL` sujos, e o mutante que lê `FORGE_REPO_URL` morre. Cumpre.
- V2.4a: a chamada a `origem_conferida` continua em `bin/forge_sempre_atual.py:637`, e o mutante que a pula morre. V2.4b (`maior_tag`) e V2.4d (fixação) não mudam. Cumpre.
- V2.4c: a leitura do commit da tag está em `:567`, local, sem rede, e reprova quando o resultado não é exatamente 40 hex. A comparação está em `:658`. A detecção cumpre, a contenção não (A1).
- V2.5: o PR não usa a pasta do cache como prova (a prova é a entrada lida por `listar`). Não há mutante porque não há código novo a mutar. Cumpre.
- V2.6: o único comando novo é um `rev-parse` local no repositório vazio de `tag_na_main`, sem `gh`, sem token e sem custo. Cumpre.
- V2.7: em `:583`, só um `add` recusado com `extraKnownMarketplaces` na saída adia. Settings ficam byte a byte iguais e não há `marketplace remove` (`test_fonte_declarada_divergente_adia_sem_mexer_nos_settings`, com mutantes dos dois operandos). Se a CLI disser outra coisa, o resultado cai em `falhou:add`, que a lista também aceita. Cumpre.
- V2.8: fora do PR-2 (não bloqueia).

## Detalhe dos achados
**A1.** Evidência: `bin/forge_sempre_atual.py:658-660` marca `falhou:sha` e faz `continue`, mas o `plugin update` já rodou. Em `checar`, a linha 734 pula o escopo, então não há C-INI e não há volta. Na abertura seguinte, a versão listada já é o alvo: o escopo não fica pendente, `checar` roda e `registrar_boa` (`:742`) grava o sha recusado. Caminho de ataque: Q3 da lista (a tag é movida no remoto entre a busca de `tag_na_main` e a nova busca da CLI no `plugin update`), ou a CLI resolve o ref num clone de catálogo diferente. O resultado é código fora da `main` rodando como o dono, fora do sandbox, a partir da sessão seguinte, e ainda registrado como a versão para onde voltar. Severidade: média (exige controle da tag no remoto; impacto é execução de código como o dono), bloqueante por ser requisito V2.4 com gatilho. Correção mínima: (1) o escopo com `falhou:sha` não pode ficar ativo nem virar boa. Com última boa, ele entra na lista de `voltar` como reprovado. Sem ela, grava aviso persistente em `estado["aviso"]` e o sha recusado no estado. (2) `checar` não chama `registrar_boa` para um sha igual a um sha recusado. (3) A linha do terminal não diz "segue na <velha>" quando o `installPath` já mudou. (4) Teste com as duas rodadas de S1 e S2, e o mutante de cada parte. Esforço: P/M. Dono: o autor do PR 1587 (dono de `bin/forge_sempre_atual.py`).

**A2.** Correção mínima: trocar `self.sha_da_tag and` por uma falha (`falhou:sha` com "sem sha conferido") quando o sha falta, e inverter o teste de `tests/test_sempre_atual.py:1491`. Esforço: P. Dono: o mesmo autor.

Fora do delta (vira cartão, não bloqueia este PR): `voltar` (`bin/forge_sempre_atual.py:766`) reinstala a última boa pelo mesmo `origem_conferida` + `plugin update`, mas sem comparar o sha instalado com o conferido. É a mesma classe de V2.4c no caminho de volta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head 414fe084 verde em todos os checks concluídos (suíte 10/10, instalação, mutação das duas specs, teto de pulados). Só `bateria (espera parecer)` está pendente, porque aguarda este parecer. Rodei localmente `AberturaInstalaATag` e `OrigemDaTag` (20 testes, ok), o oráculo (59, ok) e as sondas S1 e S2 numa pasta de rascunho, pelo próprio arcabouço `Dentro`, com HOME temporário e CLI fingida, sem rede. Não rodei varredura de segredos nem SAST: o diff não traz credencial nem dependência nova.

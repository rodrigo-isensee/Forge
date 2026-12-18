---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hist-parecer-sha-nao-commit
commit: b502e2d450ea95535629ba14ad50c912bf3cc2c8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049, HIST-PARECER-SHA-NAO-COMMIT (PR 1589, PR-1, só a leitura)

Etapa E1.2823, primeira rodada. Diff inteiro `develop...b502e2d4` (base 573b5309): `bin/forge-check`, `bin/forge-testes`, um fragmento do changelog, três specs de mutante realinhadas, três specs novas e `tests/test_hist_parecer_sha_nao_commit.py`. Conferido contra os ataques de `docs/security/ameacas/v049-hist-parecer-sha-nao-commit.md` (quadro).

Afrouxamento real: não. O leitor só passa a aceitar a linha X quando X é o blob que C grava num arquivo do `diff C^1 C`, e C segue por todas as conferências de antes. Nenhuma invariante, teste ou mutante sai: as três specs realinhadas (`revisor-wt-e6a-1.json`, `revisor-wt-e6a-3-2.json`, `v0479-trilha-forge-check-3.json`) mantêm a guarda e o teste e só trocam o `de`/`para` para o código novo.

## Gatilhos
Gatilhos: controles do Forge (o leitor decide o parecer vigente de cada portão no `pr`, na volta, no `entrega` e no sha256 da descrição).

## Achados
- A1 (recomendado) bin/forge-check:3020 · não explorável: a falha fechada segue. Falta a mensagem própria `correção <C7> sem efeito`: com uma correção sem vínculo, o X segue ilegível com a dica do blob, que manda gravar outra correção e não diz que a já gravada não vincula. Dar a mensagem própria quando há correção para X.

## Sondas

## Detalhe dos achados
Ataques conferidos contra o código:
- **A1** (commit ausente não sai): o pulo exige `x in blobs_gravados(C)` (`bin/forge-check:3008`), nunca a falha do diff. O gitlink (160000) e o apagado ficam fora pelo modo (`:2982-2988`). Testes `test_a1_commit_ausente_nunca_sai_pela_correcao` e `test_a1_gitlink_ou_apagado_com_o_sha_nao_vinculam`. A mensagem do ausente continua sendo `rode git fetch` (`:3016-3023`, `test_sem_correcao_segue_ilegivel_e_diz_que_nao_e_commit`).
- **A3** (outro blob): (a) e (b) em `test_a3_blob_de_outro_arquivo_ou_de_outra_rodada_nao_vincula`. (c) Corpus real, rodado por mim na cópia com o histórico do origin sobre o `docs/pedidos/v049.md` do quadro: a develop dá 3 ilegíveis (71963f5e, 87bdb853, 4f3be2c7). O head dá 0, e o mapa dá 713545fe, 31623492 e 2fbbac8e para os três arquivos do modelo. O desvio é o achado A1: não existe a mensagem `sem efeito`, mas a falha continua fechada.
- **A5** (prefixo): `[0-9a-f]{7,40}` com `\b` e `x.startswith(h[0])`, sem truncar (`:3002`, `:3008`). Os casos de 6 caracteres, maiúsculo, sha alheio e prefixo de dois X estão em `test_a5_prefixo_curto_maiusculo_ou_de_outro_sha_nao_tira`.
- **A7** (reversão): C entra na posição de X e a linha da correção sai da lista (`:3009-3013`). Teste `test_a7_a_correcao_vale_na_posicao_da_linha_corrigida`.
- **A8** (dois shas): a correção exige um só `parecer conferido <sha40>` e um só `no lugar do blob` (`:3003-3005`). A regex de contagem e `PARECER_CONFERIDO` (`:2704`) aceitam a mesma forma (`\b`, 40 hex minúsculos, sem crase), então o C capturado pela regex gulosa é o único da linha. O mutante natural (C = último sha) morre em `test_a8_dois_shas_ou_duas_marcas_na_linha_nao_corrigem`, porque o último sha (p1) vincula o blob.
- **A10** (escrita): fora deste PR. A E1.2808 deixa a escrita (`anotar` e hook) para o PR-2. A leitura não pressupõe a escrita conferida (A12), então o PR-1 sozinho não abre caminho.
- **A13** (custo): uma chamada `diff` por linha, com cache por `(raiz, P)` só do lido (`:2968-2979`), e uma `diff --raw` por linha candidata a correção. Medido no v049 real (887 linhas): head com 889 chamadas ao git em 3,1 s, develop com 890 em 3,1 s. No `entrega`, o `merges_nao_conferidos` (`:3122`) passa a rodar os diffs, mas aquece o cache do `pareceres_conferidos` logo abaixo (`:4565`), e o total fica igual. O teto do `test_a13_chamadas_do_git_crescem_com_as_linhas` é folgado (o cache esconde as 160 linhas repetidas), mas a medida real confirma o orçamento.
- **A14** (leitor único): `PARECER_CONFERIDO` é usado só na definição e em `conferidos_do_historico` (o AST em `test_a14_um_so_leitor_e_os_dois_dao_os_mesmos_shas`). `merges_nao_conferidos` usa a função. O outro leitor que sobra fora do Python é `bin/forge-fechar:2536`, que só busca objetos e não decide veredito.

A1: evidência em `bin/forge-check:3016-3023` (o ramo `não é commit (blob)` não olha a correção que existe). Caminho de ataque: nenhum, porque X segue ilegível e o `pr` sai rc≠0. Severidade: informativa. O custo é de operação: o Jarvis pode gravar correções em laço. Correção mínima: em `conferidos_do_historico`, guardar as correções sem vínculo por X e, em `motivo_do_ilegivel`, sair com `correção <C7> sem efeito: <h> não é o blob do parecer que <C7> muda`. Teste de comportamento junto. Esforço P. Dono: tech-lead.

Suíte: o CI do head b502e2d4 está verde em todos os checks, fora `catraca` (rodada antiga superada no mesmo head), `bateria (espera parecer)` e `catraca (espera rótulo)`. Mutação das seis specs do diff verde. Rodei `tests.test_hist_parecer_sha_nao_commit`: 15 testes OK.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git, gh (leitura), python3 (o teste novo e a medida no histórico real). Faltam no PATH a ferramenta de segredos, a de dependências, o SAST e os linters de workflow; é uma lacuna, que os passos do CI cobrem. O `forge-check pr v049 --previo` do plugin vigente sai rc=1 pelas 3 linhas de blob, que é o próprio defeito que este PR conserta.

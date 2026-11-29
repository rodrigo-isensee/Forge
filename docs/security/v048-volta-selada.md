---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-volta-selada
commit: 7b748f753cf3ad9ffa3e0348e193e592b6b0f2c0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (volta parte só de brief selado; E14.374, 1ª rodada, E14.381)

1ª rodada no head 7b748f75 (PR #1013). Li o diff inteiro `origin/develop...7b748f75`: `bin/forge-check` (`selado`, `voltas_da_branch`, `gerar_volta`, `conferir_volta`), o teste novo, as fixtures ajustadas, a spec de mutante e a skill.

## Gatilhos
Gatilhos: controle de processo protegido (`bin/forge-check`, contagem de voltas do `R-QA` e anterior da volta do `R-BRIEF`).

## Achados
- A1 (bloqueante) bin/forge-check:4904 · Brief de volta selado e depois editado (1 byte) sai da contagem: o sha não bate, deixa de ser volta e sucessor, e `gerar --volta` do anterior volta a dar "volta 1" (S1). Antes do PR ele contava. Isso zera a contagem da 3.ª volta do R-QA.
- A2 (recomendado) bin/forge-check:5107 · `conferir_volta` aceita como anterior um brief sem selo: só confere o sha do `Volta-de:` (S2, `volta: ok`). O `gerar` recusa. O objetivo pede a recusa também na conferência, e sem ela os blocos copiados são conferidos contra um texto que nunca foi selado.

## Sondas
- S1 · VoltaSelada: selar v0; gerar volta 1 e selar; acrescentar "\n" ao arquivo da volta 1; `brief gerar --volta <v0>` · espera: rc 1 "já tem volta" · obtido: rc 0 "## Entregar (volta 1)", e a conferência sem "já tem volta"

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:4904`, `if not selado(selos, arq, conteudo): continue`. O mesmo critério de sha serve para escolher o anterior (`gerar_volta`, :4945-4948) e para contar (`voltas_da_branch`). Só o hook `conformidade` grava a linha `brief selado`, e ninguém a escreve à mão. Então um selo cujo sha não bate com o arquivo quer dizer uma coisa só: o arquivo mudou depois de selado.
- Caminho de ataque: o Jarvis é dono de `docs/briefs/` (`hooks/conformidade.json:69`). Ele está na 3.ª volta, por engano ou para fugir da restrição "só corrigir o apontado" e da dupla da 4.ª. Edita um byte de cada volta já selada e despachada e gera de novo a partir do brief original. A geração sai "volta 1" e a conferência não cobra as marcas, porque `real` fica em 1. A sonda S1 reproduziu o caso no harness do teste novo.
- No `develop`, o arquivo editado continuava contando, porque a contagem lia o `Volta-de:` de qualquer arquivo. O PR troca um defeito que falhava fechado (o rascunho contava a mais) por um que falha aberto (a volta real conta a menos).
- Severidade: média, porque contorna um controle do `R-QA` sem precisar de credencial.
- Correção mínima: na contagem (`voltas_da_branch`), basta o **nome** estar entre os selos do pedido (`arq.name in nomes`), batendo o sha ou não. O sha só se exige do anterior em `gerar_volta`, como já está. O rascunho nunca selado continua fora, porque o nome dele não tem selo. Outra saída, que também falha fechada: recusar a geração e a conferência quando algum nome selado da pasta tem sha diferente ("brief selado alterado depois do selo").
- O teste precisa mudar junto. A 2.ª metade de `test_selo_com_outro_sha_nao_vale` (`tests/test_brief_volta_selada.py:64`) afirma hoje o comportamento da sonda S1: o "rascunho com selo de outro conteúdo" é justamente o selado editado. Ela passa a esperar "já tem volta". Acrescentar um teste com a S1 literal e um mutante que volte a contagem para o sha.
- Esforço P. Dono: autor do PR (`bin/forge-check` é protegido; rótulo do time depois das revisões).

**A2.** Evidência: `bin/forge-check:5093-5107`. `conferir_volta` lê o anterior e compara só o sha do `Volta-de:`, sem `selado(...)`. A sonda S2 tirou o selo da volta 1 e fez a volta 2 apontar para ela. Resultado: `volta: ok` e `resultado: aprovado`.
- Caminho de ataque: um brief escrito à mão aponta para um anterior que nunca foi selado e que o próprio Jarvis escreveu. Os blocos copiados (`SECOES_COPIADAS`) passam a ser conferidos contra esse texto, e não contra o que foi aprovado e despachado.
- A contagem não cai, porque `real` usa `n_anterior + 1`. Por isso o achado é recomendado e não bloqueante. Ele já existia antes do PR, mas o objetivo da E14.374 pede a recusa "na geração e na conferência".
- Severidade: baixa.
- Correção mínima: em `conferir_volta`, depois da conferência do sha, `if not selado(selos_do_pedido(pedido_txt), arquivo, conteudo)`: reprovar com a mesma frase do `gerar`. Teste: a S2.
- Esforço P. Dono: autor do PR.

**Cartão fora do delta, para depois do merge:** apagar um brief selado também o tira da contagem. Isso já acontecia antes do PR, porque a contagem anda pelo glob da pasta. Para fechar, seria preciso contar pelos selos do Histórico, com o `Branch:` gravado no próprio selo. Fica como cartão para o Jarvis abrir, sem bloquear este PR.

O que está certo:
- `selado` compara o par (nome, sha256) com os selos do `## Histórico`.
- Selo com sha errado não serve de anterior (`test_selo_com_outro_sha_nao_vale`, 1.ª metade).
- O rascunho não sobe a numeração nem o "já tem volta" (`test_volta_parte_do_selado_e_ignora_o_rascunho`, `test_conferencia_ignora_o_rascunho_na_contagem`).
- O próprio brief fica fora da contagem (`test_volta_selada_reconferida_nao_e_sucessora_de_si`).
- `import io` saiu sem uso restante. A leitura passou a ser do arquivo inteiro, mas só para os nomes selados, o que limita o custo.

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- Rodei `python3 -m unittest tests.test_brief_volta_selada` no clone de revisão: 7 testes, OK.
- Rodei as sondas S1 e S2 por um teste descartável fora do repositório, que herda `VoltaSelada`.
- O delta não traz credencial, dependência nem workflow, então não usei ferramenta externa.
- CI do PR #1013 no 7b748f75, quando conferi: verdes `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca (conferência)`, `catraca (espera rótulo)`, a instalação e a árvore provada. As cinco partes da suíte 3.12 estavam pendentes. Por isso não gravo a linha de CI verde, e o parecer não depende dela, porque já reprova pelo A1.

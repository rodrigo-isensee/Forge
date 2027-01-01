---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-mensagem-de-volta
commit: 1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, PR 2076 (E900.1607)

## Rodada 1: achados sobre o fa188ff4a
- A1 (bloqueante) bin/forge_parecer_de_volta.py:68 · a causa "outra rodada" sai sempre que há código depois do `commit:`, mas a entrega não recusa por isso: recusa por falta de brief selado, veredito trocado ou inválido, ou outro pedido. Reproduzido (S1 a S4): a causa é falsa e a saída indicada não resolve.
- A2 (recomendado) bin/forge_parecer_de_volta.py:49 · `causa_da_recusa` repete o nome de outra função do bin/forge-check (linha 13729), que explica a recusa por worktree com outra assinatura. Um nome próprio, como `causa_do_parecer_recusado`, evita a confusão na busca.

## Rodada 1: sondas
- S1 · parecer de review da própria branch sem brief selado, e código depois; em seguida só o selo sobre o mesmo `commit:` · espera: a causa não pede revalidação · obtido: causa "outra rodada", rc 1; só com o selo, sem revalidar, rc 0 (cumpriu)
- S2 · o mesmo parecer, revalidado sobre o código de agora como a causa manda, ainda sem brief selado · espera: a saída indicada resolve · obtido: rc 1, a mesma recusa, agora sem `causa:`
- S3 · parecer selado com o veredito trocado no mesmo `commit:`, e código depois · espera: sem `causa:` (o PR diz que esse motivo fica sem ela) · obtido: causa "outra rodada"
- S4 · parecer selado com `parecer: pendente` ou com `pedido: outro`, e código depois · espera: sem a causa "outra rodada" · obtido: causa "outra rodada" nos dois

## Rodada 1: parecer
Reprovado por A1. O restante está correto.

**A1.** `parecer_de_portao_da_branch` decide por tipo, branch, veredito, pedido, `commit:` igual ao `Revisar-sha:` de um brief selado e veredito não trocado. Código depois do `commit:` não está entre as condições: o teste `test_parecer_aceito_de_outra_rodada`, deste PR, mostra o parecer selado aceito com código em cima. A linha 68 pergunta outra coisa (`fora_de_parecer`) e por isso acerta só por coincidência.

O `test_outra_rodada` não pega o defeito: cria o parecer com `selar=False` e, na "revalidação", grava também o brief selado. Quem faz a entrega cumprir é o selo.

Por que bloqueia: dizer qual é a causa e como sair é o requisito do item; a descrição do PR afirma que essas recusas seguem sem `causa:`; e "uma linha `causa:` que indique a causa errada" é o critério de reversão do próprio PR.

Sugestão: decidir "outra rodada" pelo mesmo dado que a entrega usa, os `Revisar-sha:` selados do portão para a branch e o pedido. É de outra rodada quando o `commit:` não está entre eles e há brief selado de um código mais novo. Sem brief selado nenhum, dizer isso ou ficar sem causa. Veredito trocado, veredito inválido e outro pedido ficam sem essa causa. As sondas S1 a S4 viram teste. As causas "outra branch" e "outro portão" são condições reais da recusa e estão certas.

**O veredito da entrega não muda em caso nenhum:** confere. A linha nova é sempre `(texto, False)`, só nasce depois de uma linha que já reprova, e todo ramo do laço termina com a linha do próprio arquivo, então `linhas[-1]` é a dele.

**Teto de condições do bin/forge-check:** confere. 4960 na base e no head, contadas pelas funções do `forge-mutante` (máximo 5000); a chamada nova não tem condição.

**`afrouxamento real:` não.** A conferência da entrega não muda. O selo passa a aceitar só o parecer que a mesma branch no servidor, contendo a local, já traz com a `branch:` certa (falso alarme do QA do PR 2069); em troca, recusa o nome com caractere de controle e o que passou a ser alheio no servidor. Divergentes, apagado, sem `branch:` e reescrita em outra branch seguem recusados, com teste. A catraca pede o rótulo porque o bin/forge-check é controle.

**Valor esperado trocado**, que a catraca manda conferir (`SeloLigado.test_parecer_de_outra_branch_nao_sela`): legítimo, acompanha o texto com a condição (A1 do review do PR 2069).

**Testes e mutantes:** `tests.test_entrega_mensagem_de_volta` e `tests.test_parecer_de_volta`, 45 testes, OK. `forge-mutante --cobertura` na Base-sha: toda condição mudada coberta; a mutação das quatro specs está verde no CI. Junção com a develop `5b2455168` sem conflito.

**Tamanho e commits:** 76 linhas acrescentadas em bin/, dentro do teto; um commit por ponto.

CI da rodada 1: verde no fa188ff4ae72f63a9a4998ce9128d3137cb2f1c0.

# Rodada 2: revalidação do delta (E900.1622)

Delta lido: `fa188ff4ae72f63a9a4998ce9128d3137cb2f1c0..0418fc920f8abc8a45d83e32c48ae63c945a2e01` (um commit, E900.1638; 6 arquivos).

## Rodada 2: achados sobre o 0418fc920
- A3 (bloqueante) tests/mutantes/v052-entrega-mensagem-de-volta.json:9 · o mutante da guarda `ultima[1]` (o arquivo aceito não ganha causa) sobrevive no CI do head. O conserto mudou o que o teste dele exercita: no parecer ancorado a causa já não sairia sem a guarda. Ela segue necessária (S6), e nenhum teste a prova.
- A4 (bloqueante) bin/forge_parecer_de_volta.py:116 · a catraca reprova o head por R-QA: a condição da base (linha 56, `not (e_parecer(nome) and any(...))`) sai como `apagada`. Ela foi movida para `pareceres_do_brief`, com mutantes, mas a ferramenta já não a pareia, e falta a isenta com o motivo.

## Rodada 2: sondas
- S1 · parecer da própria branch sem brief selado, e código depois; em seguida só o selo sobre o mesmo `commit:` · espera: a causa é a falta do selo, e o selo resolve · obtido: causa "não tem brief selado do portão", rc 1; só com o selo, rc 0
- S2 · o mesmo parecer revalidado sobre o código de agora, ainda sem selo; depois com o selo · espera: a causa segue sendo o selo, e ele resolve · obtido: a mesma causa com o `commit:` novo, rc 1; com o selo, rc 0
- S3 · parecer com o veredito trocado no mesmo `commit:`, e código depois, sem e com selo do código novo · espera: sem `causa:` · obtido: sem `causa:` nos dois, rc 1
- S4 · parecer selado com `parecer: pendente` ou com `pedido: outro`, e código depois · espera: sem `causa:` · obtido: sem `causa:` nos dois, rc 1
- S5 · parecer do código antigo e brief selado do portão para o código novo; depois só a revalidação · espera: causa "outra rodada", e a revalidação resolve · obtido: causa "outra rodada", rc 1; revalidado, rc 0
- S6 · parecer com `branch: melhoria/y` aceito porque o brief do autor declara `docs/`, com o código do head e com o mutante da guarda `ultima[1]` · espera: aceito sem `causa:`, e o mutante aparece · obtido: no head, rc 0 sem `causa:`; com o mutante, rc 0 com a causa "outra branch"

## Rodada 2: parecer
Reprovado por A3 e A4, os dois na prova do código. O comportamento está correto.

**A1, fechado.** A causa do selo e da rodada sai de `parecer_de_portao_da_branch` e de `revisados_selados`, o mesmo dado da entrega. As sondas S1 a S4 refeitas dão a causa da recusa, e a saída indicada, seguida sozinha, faz a entrega cumprir; onde o selo não resolve, não há causa. Cada uma virou teste.

**A2, fechado.** A função chama-se `causa_do_parecer_recusado`, sem repetir nome do bin/forge-check.

**A3, como fechar.** Um teste com o parecer de outra branch aceito pelo escopo declarado (`arquivos: bin/app, docs/`), rc 0 e sem `causa:`, e o mutante apontando para ele. A S6 mostra que ele mata o mutante.

**A4, como fechar.** Uma entrada em `isentas` da spec, com o trecho da condição antiga e o motivo: movida para `pareceres_do_brief`, provada pelos mutantes de `v052-entrega-parecer-de-volta-2.json`. Reproduz com `bin/forge-mutante --cobertura --base d30ecbb7f213d1448442d1803523fe36f4d0e9de`. Com `--base` no head da rodada 1 a falta não aparece; antes do envio, rode com a Base-sha.

**Por que bloqueiam:** são dois checks vermelhos do head, e o CI vermelho não aprova. Nenhum pede rótulo: os dois se fecham com teste e spec.

**Defeito novo no comportamento:** nenhum achado. A linha `causa:` segue informativa, e o veredito não muda. O `branch:` do parecer só é impresso com forma de nome de branch e cortado em 100 caracteres.

**`afrouxamento real:` não.** O delta só muda o texto que explica uma recusa já decidida; nenhuma condição de aceite da entrega ou do selo mudou.

**Testes:** `tests.test_entrega_mensagem_de_volta` e `tests.test_parecer_de_volta`, 54 testes, OK. Junção com a develop `7835ebbd6` sem conflito. 108 linhas acrescentadas em bin/ no PR, dentro do teto.

**CI do head, concluído:** vermelhos `mutação (specs do diff)` de `v052-entrega-mensagem-de-volta.json` (A3), `catraca (conferência)` e `catraca` (A4), e `bateria`, o check que reúne os outros. As 10 partes da suíte, a instalação e as outras três specs de mutação estão verdes.

# Rodada 3: revalidação do delta (E900.1622)

Delta lido: `0418fc920f8abc8a45d83e32c48ae63c945a2e01..1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795` (um commit, E900.1650; 2 arquivos em tests/, nada em bin/).

## Sondas
- S1 · guarda `ultima[1]` retirada de `causa_do_parecer_recusado` numa cópia temporária, com os testes de `SemCausa` · espera: o teste novo falha · obtido: 8 testes, 1 falha, a de `test_parecer_de_outra_branch_aceito_pelo_declarado`, pela linha `causa:` no arquivo aceito
- S2 · `bin/forge-mutante --cobertura` com a Base-sha do PR · espera: a linha 56 da base isenta, e nenhuma condição descoberta · obtido: `isenta`, com o motivo da spec, rc 0

## Parecer
Aprovado. Os dois bloqueantes da rodada 2 estão fechados, e o delta não traz defeito novo.

**A3, fechado.** O teste novo é o caso da S6 da rodada 2: o brief do autor declara `docs/`, a entrega aceita o parecer de outra branch (rc 0, com a linha `escopo: ok`) e não sai `causa:`. O mutante aponta para ele e morre, aqui e no CI. Dos testes de `SemCausa`, só ele pega a retirada da guarda.

**A4, fechado.** A condição da linha 56 da base está em `isentas`, e o motivo é verdadeiro: `pareceres_do_brief` filtra com a mesma condição, sem o `not`, e os dois mutantes citados trocam cada um dos operandos dela. A catraca já não aponta a condição.

**`afrouxamento real:` não.** O delta só muda teste e spec. A isenta não esconde condição perdida, porque a condição segue no código e provada. A catraca pede o rótulo do dono porque o PR muda o bin/forge-check, que é controle.

**Testes:** `tests.test_entrega_mensagem_de_volta` e `tests.test_parecer_de_volta`, 55 testes, OK. Junção com a develop `40b2e6fab` sem conflito.

- ci: 1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795 verde

Ficam pendentes só os status `bateria (espera parecer)` e `catraca (espera rótulo)`.

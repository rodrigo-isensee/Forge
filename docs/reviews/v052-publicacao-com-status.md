---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-publicacao-com-status
commit: d00f1669eba1d3da56b498d5e4219aae7b70501a
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2131, rodada 3 (E900.2094)

Delta lido: `84218c607cbffdd2ea35e69df8da9c39311ce63f..d00f1669eba1d3da56b498d5e4219aae7b70501a` (1 arquivo novo, `tests/mutantes/v052-publicacao-com-status-2.json`, 36 linhas; nenhum código nem teste mudou). As rodadas 2 e 1 estão no fim, sem mudança no texto; só os títulos delas ganharam o número da rodada.

## Sondas
- S6 · `bin/forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145` sobre o código do head · espera: rc 0, nenhuma guarda sem mutante · obtido: rc 0, nenhuma linha `sem mutante`; bin/forge-check:4036 e bin/forge_pareceres.py:397 saem como cobertas

## Parecer
Aprovado. O único bloqueante da rodada 2 caiu e o delta não traz achado novo.

**A3 caiu.** A spec nova declara um mutante para cada uma das três condições, e os três morreram no job dela no CI do PR (run 53333723891, job 165170079495, sobre o merge deste head com a base):
- bin/forge-check:4036, primeiro operando do `or`: sem a chamada que imprime a causa, o teste do registro ilegível não acha a mensagem;
- bin/forge-check:4036, segundo operando do `or`: com falso comum no lugar de `SEM_CONFIRMACAO`, volta a sair a causa do brief selado, que o mesmo teste afirma ausente;
- bin/forge_pareceres.py:397: com a condição sempre verdadeira, toda recusa vira a do `origin`, e o teste da recusa do GitHub (HTTP 401 e 404) espera a da conta.

Cada mutante troca só a sua condição, e o teste declarado afirma o comportamento dela. As três mortes são por falha do teste, sem a nota de erro que o registro põe quando o teste quebra. A `catraca (conferência)` passou de vermelha a verde, sem linha de R-QA; só restam os avisos dos dois arquivos protegidos, que pedem o rótulo.

**Os 16 mutantes da spec anterior** também morreram neste head (job 165170079497), e o job de `tests/mutantes/v049-entrega-volta-pareceres-2.json` está verde.

**A4 da rodada 2** segue recomendado, fora deste delta, e já está registrado nas ideias do pedido.

**Nesta máquina:** só a conferência de cobertura acima, que não executa mutante; nenhuma suíte nem mutação.

afrouxamento real: não. O delta só acrescenta prova; nenhuma condição, regra ou teste sai.

- ci: d00f1669eba1d3da56b498d5e4219aae7b70501a verde

# Rodada 2: v052, PR 2131 (E900.2085)

Delta lido: `347caa3a32addba121e966b546f306e88a61db8b..84218c607cbffdd2ea35e69df8da9c39311ce63f` (5 arquivos). A rodada 1 está no fim, sem mudança no texto.

## Rodada 2: achados sobre o 84218c607
- A3 (bloqueante) bin/forge-check:4036 · guarda nova sem mutante declarado, e a `catraca (conferência)` do head reprova por R-QA: os dois operandos do `or` desta linha e o `forma.search(motivo)` de bin/forge_pareceres.py:397. O PS14 troca a linha inteira, não cada operando. Na rodada 1 esse check estava verde.
- A4 (recomendado) bin/forge_pareceres.py:170 · registro local com byte fora do UTF-8 sai com `UnicodeDecodeError` cru, e não como `RegistroIlegivel`, a causa que este delta criou para ele. A entrega recusa (rc 1), sem a correção na tela. O defeito já existia na develop.

## Rodada 2: sondas
- S5 · `bin/forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145` no head · espera: rc 0, nenhuma guarda sem mutante · obtido: rc 1, 3 linhas `sem mutante`: 2 operandos de bin/forge-check:4036 e bin/forge_pareceres.py:397

## Rodada 2: parecer
Reprovado só por A3. O comportamento está certo e os achados da rodada 1 foram atendidos.

**A3.** O vermelho da `catraca (conferência)` não é só a espera do rótulo: duas linhas dela são de R-QA, por três guardas sem mutante, e ela manda declarar o mutante ou pôr R-QA no título como afrouxamento. O certo é declarar. Os testes que tocam essas guardas já existem; não executei os mutantes que faltam. Sugestão, numa spec `-2.json`, porque a atual já tem 16:
- bin/forge-check:4036, primeiro operando: `return False or SEM_CONFIRMACAO`, com `test_registro_ilegivel_manda_conferir_o_registro`;
- bin/forge-check:4036, segundo operando: `return pareceres.recusar_por_erro(selo, e) or False`, com o mesmo teste;
- bin/forge_pareceres.py:397: `if True`, com `test_recusa_do_github_manda_conferir_a_conta`.

Antes do envio, o `--cobertura` acima tem de dar rc 0.

**A1 caiu.** S1 a S3 refeitas no head, com o `gh` falso: rc 1 nas três, e a causa do brief selado não sai em nenhuma. S1 diz "o GitHub respondeu e não tem o status dela"; S2, "o status mais novo no GitHub é o de outra publicação"; S3, só a causa da rede. O mesmo vale para review e segurança, que antes só diziam "não conferido ou superado". O parecer sem linha no registro segue com a causa do selo.

**A2 atendido.** O `origin` por caminho local (S4) manda apontar o `origin`, sem chamada do `gh`. Registro ilegível e HTTP 4xx têm causa e correção próprias; HTTP 502 sai como "sem resposta do GitHub que se leia", e a falha de DNS, como rede.

**Nada passa a ser aceito:** `SEM_CONFIRMACAO` é falso em todos os usos de `ancorado` e só cala a linha `causa:`, que nunca muda o veredito. O ramo do registro ilegível também devolve falso.

**Leituras e prazo:** sem mudança. Uma leitura paginada do `gh` por parecer que passou nas outras conferências, três com review, QA e segurança, com 60 s de prazo cada e 180 s no pior caso. Com `origin` ou registro ilegível, nenhuma.

**A entrega normal segue passando:** três pareceres publicados, rc 0, três chamadas. A função do head confirmou, só em leitura, as 4 publicações mais recentes do registro real.

**Mutantes, pelo registro do CI do PR:** PS1 a PS16 morreram. PS1, PS4, PS5, PS7 e PS8 provam a mesma guarda de antes: mudou só o trecho de ancoragem, e o PS7 segue tirando `TypeError` e `AttributeError`. O PS7 morre por erro do teste, que é o erro cru que a guarda evita. O job de `tests/mutantes/v049-entrega-volta-pareceres-2.json` está verde.

**CI do head:** suíte (10 partes), teto de pulados, instalação, bateria e mutação verdes; `catraca (conferência)` e `catraca` vermelhas, por A3. Por isso não há linha de CI verde desta rodada. Nesta máquina rodaram só os 10 testes do delta, verdes, e as sondas.

afrouxamento real: não. O delta muda a mensagem da recusa e amplia os erros que recusam sem quebrar; nenhuma condição, regra ou teste sai.

# Rodada 1: v052, PR 2131 (E900.2068)

## Rodada 1: achados sobre o 347caa3a3
- A1 (bloqueante) bin/forge_pareceres.py:373 · com resposta do GitHub e status que não bate, a função devolve False calada e a entrega imprime `causa: ... não tem brief selado do portão ... peça o brief selado`. A causa é a publicação não confirmada. Sem rede, as duas causas saem juntas. Reproduzido (S1 a S3).
- A2 (recomendado) bin/forge_pareceres.py:376 · toda `Recusa` sai como "sem resposta do GitHub" e "confira a rede", também a que nasce antes da chamada: `origin` fora da forma https ou ssh, ou registro ilegível. O motivo certo está entre parênteses, mas a correção indicada não serve (S4).

## Rodada 1: sondas
- S1 · parecer de QA da volta registrado, GitHub responde sem status do papel no commit · espera: a recusa diz que a publicação não foi confirmada · obtido: rc 1, `causa: docs/qa/x.md não tem brief selado do portão`, sem citar a publicação
- S2 · o mesmo parecer publicado, e no GitHub o status mais novo do papel é o de outro texto, reprovado · espera: a recusa diz que o status mais novo é outro · obtido: rc 1, a mesma causa do brief selado
- S3 · o mesmo parecer publicado, `gh` sem rede · espera: só a causa da rede · obtido: rc 1, a causa do brief selado e, no stderr, a da rede, com duas correções diferentes
- S4 · o mesmo parecer publicado, `origin` por caminho local · espera: a correção aponta o `origin` · obtido: "sem resposta do GitHub (o `origin` da cópia não é um repositório lido ...); Corrigir: confira a rede", sem nenhuma chamada do `gh`

## Rodada 1: parecer
Reprovado por A1. A decisão (aceitar ou recusar) está correta em todos os casos sondados; o que falta é a mensagem.

**A1.** Para o parecer que passou em tudo menos na confirmação, `causa_do_parecer_recusado` (bin/forge_parecer_de_volta.py:75) ainda conclui que só falta o brief selado, porque não conhece a condição nova. Por que bloqueia: a causa certa quando o GitHub respondeu e o status não bate é requisito desta etapa, e a causa errada na linha `causa:` já foi bloqueante no review do PR 2076, que criou essa linha. Quem lê a saída vai atrás de um selo, e não da publicação. No review e na segurança, a linha é "parecer não conferido ou superado", também sem citar a publicação.

Sugestão: o `confirmado_no_github` diz no stderr também o caso respondido ("o status mais novo de `<contexto>` em `<sha>` não é o desta publicação; Corrigir: publique de novo com `forge-check parecer publicar`"), e a causa do brief selado não sai para o parecer recusado só pela confirmação. As sondas S1 a S3 viram teste, com a ausência da causa errada afirmada; hoje `test_linha_sem_status_no_github_segue_fora` afirma só que a frase da rede não aparece. O parecer sem linha no registro já recebia a causa do selo antes deste PR: fora do escopo.

**Nenhum caminho da volta publicada dispensa a confirmação:** confere. `parecer_publicado_na_volta` é o único ponto da entrega que lê o registro de publicações, tem um só retorno verdadeiro e ele passa pela confirmação. Os outros ramos que aceitam parecer (brief selado, `parecer conferido`, registro de autoria, parecer mesclado sobre a versão que abre a volta) não usam esse registro e não mudaram.

**Leituras e prazo:** uma chamada paginada do `gh` por parecer que passou nas outras conferências, três com review, QA e segurança; prazo de 60 s cada, 180 s no pior caso. Medido: três chamadas na volta com três pareceres, nenhuma no parecer sem linha no registro.

**A entrega normal segue passando:** confere. Com três pareceres publicados, rc 0. A função do head, só em leitura, confirmou as 12 publicações mais recentes do registro real contra o GitHub, em 0,4 a 0,8 s cada. Isso cobre o que o PR lista como não verificado.

**Testes e mutantes:** no registro do CI do PR, os 9 mutantes de `tests/mutantes/v052-publicacao-com-status.json` morreram, e o job de `tests/mutantes/v049-entrega-volta-pareceres-2.json` está verde. Nenhuma suíte nem mutação foi rodada nesta máquina.

**Junção da base:** a árvore do commit de merge é a mesma que o `git merge-tree` dá para os dois pais; sem resolução à mão.

**Tamanho e código:** 13 linhas de código, um comportamento, reuso de `statuses_de` e `tem_status`; a rede fica por último.

afrouxamento real: não. A mudança só acrescenta uma exigência; nenhuma condição, regra ou teste sai, e a falha do GitHub recusa.

- ci: 347caa3a32addba121e966b546f306e88a61db8b verde

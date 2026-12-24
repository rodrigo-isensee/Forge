---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-r-teto-texto-do-semaforo
commit: f8992778f433e93549e6a1d24d8eef64e82d066f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (E1.3804), PR 1715, texto da R-TETO sobre as tarefas pesadas

Escopo: diff `8cf4145d..f8992778`, 3 arquivos: `docs/regras/R-TETO.md` (1 linha), `tests/config.json` (2 trechos protegidos trocados) e o fragmento `changelog.d/v049-r-teto-texto-do-semaforo.md`. Nenhuma linha de código. O revisor não é o autor.

- ci: f8992778f433e93549e6a1d24d8eef64e82d066f verde
  - Runs 51563192653 (CI) e 51563192840 (Catraca), os dois com headSha f8992778 e `success`. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A1 (recomendado) docs/regras/R-TETO.md:16 · a regra não diz que a vez é uma só por projeto (worktrees somam; clone separado conta à parte). Quem lê espera paralelo onde o hook põe em fila. Sugestão: "uma por projeto; entre projetos, pela carga e memória", quando houver orçamento de texto.
- A2 (recomendado) skills/trabalho-em-paralelo/SKILL.md:11 · cita a R-TETO e ainda resume "pesado um por vez", sem dizer que é por projeto. É a instrução que o Jarvis lê para distribuir trabalho; o índice das regras já diz "pela carga e memória".
- A3 (recomendado) .githooks/pre-push:5 · texto velho também em docs/hooks.md:163, hooks/hooks.json:2, hooks/pesado.py:2 (gera docs/indice-forge.md:94) e README.md:86; e o motivo em tests/config.json:837 diz que o texto impede pesadas em paralelo, o que ele já não faz.

## O texto novo descreve o que o código faz hoje?
Sim entre projetos, e de forma incompleta dentro do mesmo projeto.

- **Entre projetos:** `tem_folga` e `livre` (`hooks/pesado.py`) admitem outra tarefa com carga por núcleo abaixo de 0,75, memória livre a partir do maior entre 4 GB e o piso, e 15 s desde a última admissão. Sem vez viva de outro projeto, admite sempre.
- **No mesmo projeto:** `ocupada` põe em fila o pedido de outra sessão ou agente enquanto a vez do projeto está viva, seja qual for a folga da máquina.
- **Prova executada no head**, com o hook real e a medida da máquina simulada: mesmo projeto, outro agente e máquina folgada, `esperou`; outro projeto com máquina folgada, `admitido`; outro projeto com carga alta, `esperou`.
- **"em fila":** certo. Vencida a espera de 240 s, a tarefa comum segue com aviso; o mutante e a suíte dirigida recusam. A regra não promete outra coisa.
- **"Suíte inteira: uma por vez":** certo para a suíte que passa pelo `pre-push`, que tem trava própria e exclusiva. A lançada à mão fica fora dessa trava, limite que `docs/hooks.md` já declara e que este PR não muda.

## A omissão de "uma só no mesmo projeto" é aceitável?
Sim, como recomendação e não como bloqueio (A1). O leitor pode se enganar, mas o erro previsível entre sessões e agentes é esperar na fila, com o motivo na mensagem do hook. O texto antigo era falso entre projetos; o novo é verdadeiro ali e omisso no resto.

Há um ponto em que só o texto segurava: o hook não barra a mesma sessão e o mesmo agente que lançam duas pesadas (`docs/hooks.md:154` deixa isso à R-TETO). Com o texto novo, essa proibição deixa de estar escrita. Por isso o A1 vale um cartão.

## Alguém que cita a regra ficou com o texto velho?
Sim: A2 e A3. Nenhum manda fazer algo menos seguro que a regra, então não bloqueiam. Conferidos e sem ajuste:
- `docs/regras/README.md:29` já usa "pela carga e memória";
- `stacks/node-react/pronto.md:47` fala dos comandos de um projeto, onde "um por vez" continua certo;
- `agents/`, `templates/projeto/CLAUDE.md` e `skills/esperar-estado/SKILL.md` citam o ID sem repetir a frase;
- as ADRs 0002 e 0003 são registro da decisão da época.

## Afrouxamento
afrouxamento real: sim

A regra deixa de prometer uma tarefa pesada por vez, e dois trechos protegidos de `tests/config.json` são trocados. Nenhum hook, número ou limite muda, mas a obrigação escrita diminui, inclusive no caso da mesma sessão, que nenhum hook cobre. A decisão do dono de 2026-12-05 13:34, item "P2 (a)" (`docs/pedidos/v049.md`), dada pelo Controlador por delegação, autoriza alinhar o texto e as invariantes. O rótulo `afrouxa-regra` ainda não está no PR e não é deste parecer.

## Conferência
- Testes no head: `RegrasInviolaveis`, `RegrasComId`, `Orcamento`, `AntiDuplicacao` e `Neutralidade` (`tests/test_forge.py`) e `tests/test_pesado_livre.py`: `Ran 23 tests`, `OK`.
- Os dois trechos novos não casam com o texto da base: voltar a regra atrás reprova o teste. Os outros trechos da R-TETO seguem iguais.
- Sem guarda de código no diff, não há mutante a declarar.
- Commits: um de mudança e um de merge da `develop`, em Conventional Commits. O título do PR destaca o afrouxamento, e o corpo traz a decisão, a medida, o critério de reversão e a omissão do A1.

## Parecer
Aprovado. O texto fica mais próximo do código que o anterior e segue a decisão do dono. A1, A2 e A3 são recomendações para cartão depois do merge.

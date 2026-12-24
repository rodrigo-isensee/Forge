---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-r-teto-texto-do-semaforo
commit: f8992778f433e93549e6a1d24d8eef64e82d066f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1715, texto da R-TETO sobre as tarefas pesadas, E1.3805)

- ci: f8992778f433e93549e6a1d24d8eef64e82d066f verde

## Gatilhos
Gatilhos: controles do Forge (`docs/regras/`, `tests/config.json`).

## Conclusão
Aprovado, com dois recomendados não exploráveis. Li o diff inteiro (3 arquivos, nenhum de código) contra `hooks/pesado.py`, `bin/forge_semaforo.py` e `.githooks/pre-push`.

**Algum controle deixa de valer?** Nenhum controle executado por código. `hooks/`, `bin/`, `.githooks/` e `scripts/` são iguais aos da `develop`. O que muda é a promessa e, com ela, a obrigação escrita nos casos que só o texto cobre (A1).

**O texto diz o que o código faz?** Entre projetos, sim; dentro do projeto, é omisso.
- Entre projetos: com outra vez viva, `tem_folga` (`hooks/pesado.py:210`) e `livre` (`hooks/pesado.py:182`) admitem pela carga, pela memória e pelo intervalo entre admissões. O texto antigo era falso aqui.
- No mesmo projeto: `ocupada` (`hooks/pesado.py:236`) segura a tarefa de outra sessão ou agente, mesmo com a máquina folgada. O hook é mais estrito que o texto.
- "Em fila": vencido o prazo, o mutante e a suíte dirigida recusam, e a tarefa comum segue com aviso (`hooks/pesado.py:519`). Já era assim, por decisão do dono de 29/11.
- "Suíte inteira: uma por vez": mantém o sentido. A trava exclusiva do `.githooks/pre-push:544` não muda; a suíte lançada à mão fica fora dela, limite já declarado em `docs/hooks.md`.

**A decisão do dono cobre a mudança?** Sim. A decisão de 2026-12-05 13:34, item "P2 (a)", manda alinhar o texto da `R-TETO` e as invariantes de `tests/config.json` ao semáforo, e o diff faz só isso. Ela está gravada no pedido como dada pelo Controlador, por delegação do dono; conferi o registro, não a delegação. A parte "o rótulo o Controlador aplica" não vale mais: em 2026-12-07 (10:55 e 11:32) o dono decidiu que só ele aplica o rótulo. O PR segue sem rótulo, e a `catraca` o espera.

afrouxamento real: sim. Nenhum hook, número ou limite muda, mas a regra protegida passa a exigir menos: "uma de cada vez" deixa de estar escrito, inclusive onde nenhum hook o cobra (A1). A decisão acima autoriza. O efeito possível é de disponibilidade da máquina local; não há ganho de acesso, dado nem segredo.

## Achados
- A1 (recomendado) docs/regras/R-TETO.md:16 · não explorável: a regra não diz mais "uma por vez" onde só o texto cobria: tarefas da mesma sessão e comando fora da lista `pesados`. Sugestão: "uma por projeto; entre projetos, pela carga e memória".
- A2 (recomendado) tests/config.json:837 · não explorável: o motivo gravado para a R-TETO ainda diz que o texto impede pesadas em paralelo, o que ele não faz mais. Alinhar junto com skills/trabalho-em-paralelo/SKILL.md:11, que resume "pesado um por vez".

## Sondas

## Detalhe dos achados
- **A1:** severidade informativa, esforço P, dono `tech-lead`. O hook não segura a própria sessão (`hooks/pesado.py:463`), e `docs/hooks.md` deixa esse caso à `R-TETO` como responsabilidade do agente. A lista `pesados` vem da stack e é vazia sem ela (`hooks/_comum.py:37`), então o comando que não está nela depende do texto. Sem atacante: quem lança a tarefa é o próprio agente, e o efeito é lentidão ou falta de memória. Coincide com o A1 do review.
- **A2:** severidade informativa, esforço P, dono `tech-lead`. O motivo só explica a invariante; as duas trocadas continuam cobradas. Coincide com parte do A2 e do A3 do review.

## Provas executadas
- `git diff --quiet origin/develop...HEAD -- hooks bin .githooks scripts`: sem diferença.
- `tests.test_semaforo_carga` e `tests.test_pesado_livre`: 16 testes, OK. `RegrasInviolaveis` e `RegrasComId` de `tests/test_forge.py`: 6 testes, OK.
- Nenhum dos dois trechos novos existe na regra da `develop`: voltar o texto atrás reprova a invariante. As outras seis da `R-TETO` seguem iguais.
- CI do head: runs 51563192653 e 51563192840, `success`. Pendentes só os checks que esperam parecer e rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. A varredura de segredos, o SAST, a auditoria de dependências e o linter de workflow não estão no PATH desta revisão; li o diff e não vi segredo.

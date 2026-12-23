---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 7658e3532c3a11817e356e775a8e8deeb465ffab
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: release-0.50.5 (E2.15, só o delta)

Lido: `0945e1b5..7658e353`, ou seja, o merge dos PRs 1666 e 1670 em `bin/forge-check`, os testes deles e os dois fragmentos anexados. O resto do parecer anterior (no git) segue valendo. O código da branch em `bin/`, `hooks/`, `scripts/`, `.github/`, `migrations/`, `templates/` e `tests/` é igual ao da develop em `6de47809`.

**O A4 está fechado na branch da versão.** As quatro sondas dele voltam a bloquear, como na 0.50.4. Os dois PRs juntos não abrem porta que nenhum abria sozinho.

Gatilhos: controles do Forge (guarda de versão VD-3 e gravação da `entrega conferida`, em `bin/forge-check`), CI/CD, segredos e configuração (os dois últimos sem mudança no delta).

- ci: 7658e3532c3a11817e356e775a8e8deeb465ffab verde

## Achados
- A1 (recomendado) templates/projeto/.claude/settings.json:38 · segue aberto, com o dono e declarado no corpo do PR: o projeto criado na 0.50.5 nasce sem as duas entradas do denyWrite, como na 0.50.4, e não roda a migração 0.50.5
- A2 (recomendado) bin/forge-changelog:40 · não explorável: ninguém decide pela marca ainda. Segue aberto: completar a lista de caminhos de guarda antes do PR-1e2
- A3 (recomendado) hooks/doutor.py:376 · não explorável: o registro abertura ainda não tem leitor. Segue aberto: apagar o registro velho antes de pedir a trava, antes do PR-1e2

## Sondas
- S1 · forge-check pr v1 --raiz P/app; atraso provado em P; P/app é repositório git sem marcador, com cache de `ultima` "0.0." e 5000 noves · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; em 0945e1b5, aviso
- S2 · o mesmo de S1 no clone P/.forge/wt/x, sem marcador nele · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; em 0945e1b5, aviso
- S3 · forge-check pr v1 na worktree com marcador e atraso provado nela; o cache enorme é o do projeto · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; em 0945e1b5, aviso
- S4 · o mesmo de S1, com o cache de P/app igual a 200000 colchetes abertos · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; em 0945e1b5, erro interno

## Estado do A4
Fechado pelo PR 1670 (`bin/forge-check:13646`): cada cache é lido com proteção própria, e o erro num deles vira `erro` só daquele cache. S1 a S4 viraram teste em `tests/test_vd3_sem_marca.py`, classe `ConteudoInvalido`.

**Diferencial refeito contra a 0.50.4:** 4128 casos, com 16 conteúdos de cache no projeto e no ponto, com e sem marcador, em 5 pontos (raiz, repositório de dentro, clone, worktree dentro e fora do projeto). O resultado é igual na versão do CI e na da estação. A grade é nova e maior que a do parecer anterior, por isso os números não se comparam com os 178 de lá.

| Contra a 0.50.4 | 0945e1b5 | 7658e353 |
|---|---|---|
| bloqueio vira aviso | 16 | 0 |
| bloqueio vira erro interno | 16 | 0 |
| aviso ou silêncio vira erro interno | 390 | 0 |

As diferenças que restam no head só apertam ou trocam erro interno por aviso ou bloqueio. A grade não tem marcador nem git ilegível: esses casos, em que um aviso pode virar silêncio, estão no parecer do 1670 e declarados no corpo do PR.

## Os dois PRs juntos
- **Pela leitura:** o 1666 decide só pelo `git ls-remote` do repositório conferido e não usa cache, marcador nem `copias_de_estado`, que o 1670 mudou. O 1670 não toca a gravação. A guarda de versão roda antes da entrega.
- **Atraso provado acima, cache enorme no repositório e branch enviada:** a entrega sai com "a conferência não vale" e não grava.
- **Só um cache inválido, branch não enviada e ref de rastreio local forjada:** a guarda avisa e a recusa do 1666 barra; nada é gravado.
- **Legítimo, com um cache inválido sozinho e a branch enviada:** a guarda avisa e a entrega grava.

## Afrouxamento
Afrouxamento real: não

É o resultado da versão inteira contra a 0.50.4. O 1641, sozinho, afrouxava; o 1668 e o 1670, na mesma versão, devolvem o bloqueio.

| PR | O que muda na regra | Afrouxa? |
|---|---|---|
| 1635 | Só o pré-voo troca por aviso o parecer conferido que o git não lê; `pr`, CI e merge seguem reprovando | não |
| 1641 | A VD-3 passa a ler mais de um cache | sozinho, sim; na versão, não: 1668 e 1670 devolvem o bloqueio |
| 1650 | Só custo de CPU; mesmos vereditos | não |
| 1652 | A release cria a marca sem guarda só com as quatro condições | não |
| 1659 | Cache de outra versão do plugin passa de silêncio a aviso | não, aperta |
| 1661 | Leitura estrita da sessão em curso, sem chamador | não |
| 1666 | A entrega só grava o head que é a ponta da branch lida no origin | não, soma uma recusa |
| 1668 | Devolve o bloqueio no repositório de dentro e trata o cache que não se abre | não |
| 1670 | O erro ao ler um cache não derruba a prova dos outros | não |

A tabela do corpo do PR diz o mesmo.

## Detalhe dos achados
**A1.** Severidade baixa, sem mudança. No projeto novo, um agente ainda pode forjar pelo Bash a prova da guarda VD-3. Não é perda contra a 0.50.4. A correção é aplicar `docs/engineering/v049-trecho-deny-write.patch`; esforço P, dono da aplicação: o usuário. O corpo do PR prevê o ajuste e a nova migração para a 0.50.6.

**A2 e A3.** Severidade informativa, esforço P, dono `forge:tech-lead`. O delta não toca nesses arquivos.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- **Rodado aqui, na versão do CI:** 40 testes, OK (as classes `ConteudoInvalido`, `ErroDeLeitura` e `RepositorioDentroDoProjeto` da VD-3 e a `Entrega`). As sondas rodaram em pasta temporária. A suíte inteira fica com o CI, verde nas 10 partes.
- **Não concluído:** uma rodada local dos dois arquivos de teste inteiros parou no prazo que dei, sem resultado; por isso rodei só essas classes.
- **Lacuna:** faltam no PATH as ferramentas de segredos, de dependências, de SAST e de workflow.

---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 0945e1b581b4ac88f29c022cc7e3df5a874431bc
parecer: reprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: release-0.50.5 (E2.10, só o delta)

Lido: `8e91fd51..0945e1b5`, ou seja, o merge do PR 1668 em `bin/forge-check`, os testes dele e o fragmento anexado. Procurei também, na leva inteira contra a 0.50.4, outro bloqueio perdido. O resto do parecer anterior (no git) segue valendo, menos a linha do 1641.

O 1668 conserta o caso que review, QA e devops reprovaram. A mesma guarda ainda perde o bloqueio por outra porta, o A4. É de severidade baixa e o conserto é pequeno.

Gatilhos: controles do Forge (guarda de versão VD-3 em `bin/forge-check`), CI/CD, segredos e configuração (os dois últimos sem mudança no delta).

## Achados
- A4 (bloqueante) bin/forge-check:13643 · explorável: S1 · com atraso provado no projeto, um segundo cache `versao-nova` com número de versão enorme levanta erro fora do `try` e derruba a prova: a 0.50.4 bloqueia, a leva só avisa. Vale no repositório de dentro, no clone da área e na worktree (S1 a S3)
- A1 (recomendado) templates/projeto/.claude/settings.json:38 · segue aberto e já está com o dono, declarado no corpo do PR: o projeto criado na 0.50.5 nasce sem as duas entradas do denyWrite e não roda a migração 0.50.5
- A2 (recomendado) bin/forge-changelog:40 · não explorável: ninguém decide pela marca ainda. Segue aberto: completar a lista de caminhos de guarda antes do PR-1e2
- A3 (recomendado) hooks/doutor.py:376 · não explorável: o registro abertura ainda não tem leitor. Segue aberto: apagar o registro velho antes de pedir a trava, antes do PR-1e2

## Sondas
- S1 · forge-check pr v1 --raiz P/app; atraso provado em P; P/app é repositório git sem marcador, com cache de `ultima` "0.0." e 5000 noves · espera: "a conferência não vale" (0.50.4) · obtido: aviso "versão não conferida" e a conferência segue
- S2 · o mesmo de S1 no clone P/.forge/wt/x, sem marcador nele · espera: "a conferência não vale" (0.50.4) · obtido: aviso "versão não conferida" e a conferência segue
- S3 · avaliar_versao(cmd=pr) na worktree com marcador e atraso provado nela; o cache enorme é o do projeto · espera: bloqueio (0.50.4) · obtido: aviso
- S4 · o mesmo de S1, com o cache de P/app igual a 200000 colchetes abertos · espera: "a conferência não vale" (0.50.4) · obtido: rc 1 com erro interno de recursão, sem a mensagem da guarda

## Afrouxamento
Afrouxamento real: sim

| PR | O que muda na regra | Afrouxa? |
|---|---|---|
| 1635 | O `pr` confere no estrito todo documento do diff. Só o pré-voo (`--previo`) troca por aviso o parecer conferido que o git não lê; `pr`, CI e merge seguem reprovando | não |
| 1641 | A VD-3 passa a ler mais de um cache, e o erro num deles descarta a prova dos outros. Aperta sem marcador, na worktree e no clone | sim, pelo A4 |
| 1650 | Só custo de CPU; mesmos vereditos | não |
| 1652 | A release cria a marca sem guarda só com as quatro condições | não |
| 1659 | Cache de outra versão do plugin passa de silêncio a aviso | não, aperta |
| 1661 | Leitura estrita da sessão em curso, sem chamador | não |
| 1668 | Devolve o bloqueio no repositório de dentro e trata o cache que não se abre; não cobre o cache que se abre e tem conteúdo que levanta erro | não, mas incompleto |

Correção do parecer anterior: ele dizia "não, aperta" para o 1641. Estava errado; não testei o repositório git dentro do projeto.

## O conserto do 1668 na leva
Com atraso provado em P e nenhum cache no ponto, a CLI desta leva bloqueia em `P/app` e em `P/.forge/wt/x`, como a 0.50.4. O merge trouxe o código do 1668 sem outra mudança em `bin/`, `hooks/`, `scripts/`, `.github/` ou `migrations/`.

## Detalhe do A4
- **Causa:** `ler_o_cache` só protege a leitura do arquivo. A conversão das versões, em `bin/forge-check:13643`, fica fora do `try`: o número com mais dígitos do que o limite da linguagem levanta erro, que sobe até `avaliar_versao` e vira aviso para a conferência inteira. O JSON aninhado demais escapa do mesmo jeito, por outro tipo de erro. A própria função promete não levantar erro "que derrubaria a prova dos outros caches".
- **Por que é perda contra a 0.50.4:** ela lia um cache só, o da primeira pasta com marcador. O conteúdo de outro cache não a alcançava.
- **Caminho de ataque:** um agente do projeto, com a cópia vigente atrasada, grava o arquivo no repositório de dentro ou no clone em que trabalha. O `denyWrite` do sandbox cobre só o `.forge/run` da raiz do projeto. Ganha a conferência `pr` por uma versão velha das guardas, com um aviso no stderr.
- **Severidade baixa:** o hook `conformidade` recusa a escrita em `.forge/run/` que ele reconhece. No repositório de dentro, plantar um `.forge/versao` já calava a guarda na 0.50.4 e ainda cala. Na raiz do projeto nada muda, e o CI não usa esse cache. No S4 o comando sai com erro, então não aprova nada.
- **Por que bloqueia mesmo assim:** é defeito provado num controle com gatilho, no trecho que o 1668 veio consertar, e a tabela do PR diz que a versão não afrouxa. Afrouxar é decisão do dono (`R-DECISAO`): ou se conserta, ou ele aceita o risco.
- **Correção mínima:** em `comparar_com_o_cache_do_projeto`, cada cache lido por uma proteção própria que devolve `erro` para falha de leitura, valor inválido, recursão e memória. O `cache_vazio` tem a mesma lacuna de recursão e pede o mesmo tratamento. Teste com S1 a S4 e um mutante que retire a proteção. Esforço P, dono `forge:tech-lead`, por PR próprio na `develop`; depois `--anexar` e aqui só o delta.
- **Correção provada em cópia de rascunho:** S1, S2 e S4 bloqueiam pela CLI, o diferencial abaixo fica sem divergência e os 53 testes de `tests.test_vd3_sem_marca` passam. Os testes atuais também passam com o defeito.

**Diferencial com a 0.50.4:** 2064 casos, com 16 conteúdos de cache no projeto e no ponto, com e sem marcador, em 5 pontos (raiz, repositório de dentro, clone, worktree dentro e fora do projeto). São 178 divergências, todas de número enorme ou de JSON fundo: 10 trocam o bloqueio por aviso, 10 trocam o bloqueio por erro interno e as outras 158 trocam aviso ou silêncio por erro interno.

## Outros bloqueios procurados na leva
Reli as linhas retiradas de `bin/`, `hooks/`, `scripts/` e do workflow contra a 0.50.4. Fora o A4, não achei bloqueio perdido:
- `autorias` passa a ler primeiro o registro do projeto, onde o hook grava.
- O slug da branch só vira o `pedido:` dos pareceres dela quando há um só, e a conferência deles não muda.
- O `--previo` só troca por aviso o caso já declarado do 1635.
- O filtro do hook `conformidade` não mudou desde o diferencial do parecer anterior (38.826 casos, sem divergência).
- O laço dos atalhos mantém as recusas do fechar e soma as do autor retomável.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: suíte (10 partes), instalação, mutação, passos e verificações longas passaram. A catraca tem duas rodadas criadas no mesmo segundo: 51216639983 passou e 51216639125 falhou só por haver rodada mais nova; precisa ser reexecutada antes do merge. Rodei aqui `tests.test_vd3_sem_marca` (53, OK) e as sondas, em pasta temporária e numa versão da linguagem mais nova que a do CI; a suíte inteira fica com o CI. Seguem ausentes no PATH as ferramentas de segredos, de dependências, de SAST e de workflow; é lacuna.

versao: 0.47.19

# Conferência da auditoria dos controles (E31.2, v0481)

Autor: agile-coach. Confere `docs/avaliacoes/auditoria-controles-2611.md` (aq, E31.1), item por item. Só leitura: não refiz as contagens das transcrições (`não medido` por mim; uso os números do aq, marcados `medido` por ele). Conferi o que dá para ler no repositório: o texto das regras, os achados recorrentes, o estudo de atrito (F1 a F6) e o estado da `develop`. Moratória respeitada: nada de regra nova; tirar controle não é controle novo, mas é afrouxar, então cada item é decisão do dono.

## Duas ressalvas que valem para a lista toda
1. **"Nenhum escape na janela" é `não medido`, não zero.** `docs/kanban/escapes.md` não existe neste checkout (`find` não achou) e o aq diz que a última linha dele é de 03/11. Sem o registro vivo, a prova "nenhum defeito pego" não distingue "o controle não pega nada" de "ninguém anotou o que ele pegou". Isso enfraquece os itens que tiram controle hoje (1, 2, 5, 6). Os itens que dependem de F1/F2/F6 estão mais seguros, porque o servidor passa a fazer o mesmo trabalho.
2. **O critério de reversão do aq ("um escape ligado ao controle volta o controle") precisa de `forge-check escape registrar` em uso**, senão nunca dispara. Recomendo ao dono: antes da primeira remoção, o Jarvis confirma que o escape está sendo registrado (ação de processo, sem regra nova).

Estado dos pré-requisitos hoje (`medido`: `git log origin/develop` e `estudo-atrito-2611.md`): F2 já entrou (#923, citado pelo aq; o brief E28.6 #927 faz o QA ler o CI). F1 está em andamento: a base do G2 está entrando (#914 autoria, #916 e #919 publicar, #878 `parecer publicar`), mas o parecer como status do commit lido pelo CI ainda não é o caminho único. F6 (nenhuma bateria na máquina, 3.14 só fumaça) é proposta, ainda não entregue. "Quando o F entrar" nos itens 1, 3, 4, 7 e 8 vale como condição, não como data.

## Os 9 itens

### 1. Hook `parecer` (R-REVIEW): remover quando o F1 entrar
- **Concordo, com a condição do aq.** 1.537 de 1.653 recusas (93%) são o hook sem entender o comando; o portão de verdade disparou 41 vezes. O hook é também o maior gerador de achado recorrente (AR-7, AR-8, AR-10, AR-11, todos em `hooks/parecer.py`: 13 ocorrências nos meus registros): cada leitura de shell nova gera uma volta de review.
- **O que quebra se sair antes do F1:** nada impede abrir PR como pronto sem parecer; hoje o hook é a única barreira local, o CI só confere depois.
- **Risco de tirar (depois do F1):** baixo; o CI passa a ler o parecer como status do commit. Risco residual: o agente abrir PR "pronto" sem parecer e só ver no CI (um ciclo de CI perdido, não defeito em produção).
- **Para o dono:** "Tirar o fiscal de pareceres da máquina assim que o parecer virar status no GitHub (F1); antes disso, manter."

### 2. Hook `conformidade` (R-CONFORMIDADE): juntar o ramo "o hook não lê o texto"
- **Concordo em parte.** 1.666 de 1.841 recusas (90%) são leitura falha, zero provando violação, e AR-13, AR-14 e AR-15 (12 ocorrências) vêm do mesmo leitor. Mas "o CI segura" só vale onde há proteção de servidor. O aq a limita a merge e envio para `develop`/`homolog`/`main`; eu limito mais: **não afrouxar o ramo que protege a diretriz 36 (projeto nunca mexe no Forge) nem `afrouxa-regra`**, porque o servidor não sabe de qual sessão veio o comando.
- **O que quebra se sair:** texto ilegível com ação crítica (variável, heredoc) passaria; num comando assim, o agente poderia gravar em `.githooks/`, `.forge/config.json` ou `.git/forge/` sem o hook ver. O aq mantém a recusa para esses caminhos: concordo, e é o que torna a junção segura.
- **Risco de tirar:** médio. É o hook que mais barra por texto, mas também o que segura 64 violações reais (46 posse de papel, 18 caminho protegido). Fazer em duas passadas: primeiro o texto ilegível sem ação crítica em caminho protegido, medir 14 dias, depois o resto.
- **Para o dono:** "Deixar passar o comando que o fiscal não entende, menos quando ele toca arquivos do próprio processo; fazer por etapas e conferir em 14 dias."

### 3. Hook `pesado` (R-TETO): remover quando o F6 entrar
- **Concordo.** 286 recusas, cada uma depois de até 240 s de fila (até 19,1 h somadas, `medido` pelo aq com `ESPERA_S`), zero defeito. Sem bateria na máquina (F6), o motivo de existir some.
- **O que quebra se sair antes do F6:** volta a rodar mais de 2 baterias locais ao mesmo tempo (ordem do dono de 22:42); a máquina fica lenta ou trava.
- **Risco de tirar (depois do F6):** baixo; é limite de recurso, não de qualidade. Ficam o teto de agentes e o tempo máximo por instância (F4).
- **Para o dono:** "Tirar a fila de testes pesados junto com o F6; antes disso, manter, porque é a sua ordem de 2 rodadas."

### 4. R-VERIFY: "a prova da suíte só é gravada pelo pre-push": remover com o F2 e o F6
- **Concordo.** 156 recusas, todas forma (o agente tentou gravar o arquivo de prova). Com F2 o CI verde no head é a prova; sem prova local, não há o que forjar (o caso #917 era exatamente forjar prova sob pressão, e sai com o arquivo).
- **Cuidado:** a parte que protege (`--no-verify`, `core.hooksPath`, `--mirror`, mover a `develop`: 27 casos reais) **fica**; o aq já diz.
- **O que quebra se sair antes do F6:** a prova local ainda existe como arquivo; sem a recusa, o agente pode gravá-la à mão e forjar. Por isso, tirar só quando o arquivo sair.
- **Risco de tirar (depois):** baixo.
- **Para o dono:** "Tirar a trava do arquivo de prova quando o arquivo em si deixar de existir (F2 e F6); as travas contra `--no-verify` e envio forçado ficam."

### 5. R-CONTRIB: "PR indicado só por número": o aq diz remover; **discordo, recomendo juntar**
- **Discordo da remoção pura.** Zero violação evitada porque a recusa existe justamente para quem **não** sabe de qual repositório é o PR: sem a branch, o hook não decide se o alvo é o Forge e, pela regra, "na dúvida sobre o alvo, falha fechado" (`docs/regras/R-LIMITES.md`, R-CONTRIB). Tirar a recusa abre uma brecha na diretriz 36 (sessão de projeto comentar ou rotular PR do Forge só pelo número). É um controle de segurança de fronteira, não de forma.
- **O que concordo:** são 88 chamadas perdidas, e na sessão do Forge a recusa é desnecessária. Proposta: **juntar** ao raio de decisão pela raiz da sessão: na sessão do Forge, PR só por número passa; na sessão de projeto, continua recusado. Isso tira o custo (que está na sessão do Forge) e mantém a fronteira. Preciso de confirmação do `tech-lead` de que o hook já separa as duas sessões antes do ramo (não li o código a fundo: `não medido`).
- **Risco de tirar como o aq propõe:** médio, e o dano seria de política (projeto mexendo no Forge), não de código.
- **Para o dono:** "Não tirar de vez: deixar o PR só por número passar na sessão do Forge e continuar recusando nas sessões de projeto."

### 6. `vigia`: aviso de "contorno": remover o tipo
- **Concordo.** Aviso, não barra; 1.090 em 9 h, 160 são `2>/dev/null` lido como alvo (falso positivo conhecido); nenhum caso confirmado, e `forge-check transcricao avisos` já exige precisão de 50% ou mais.
- **O que quebra se sair:** perde-se um sinal de que o agente contornou um bloqueio (R-CONFORMIDADE: "bloqueio não se contorna"). Mas ele só vale se for confiável; com ruído de 15% só nessa causa e sem caso confirmado, o dono já o ignora.
- **Risco de tirar:** baixo, desde que os avisos restantes continuem. Alternativa mais barata, se o dono preferir manter: consertar o falso positivo da redireção (um achado, não regra nova). Prefiro remover: é o mais simples e a precisão do aviso já está abaixo da meta da métrica LAC-L2.
- **Para o dono:** "Tirar o aviso de 'contorno': ele gritou 1.090 vezes em 9 horas e nenhuma foi confirmada."

### 7. CI `bateria (pareceres)`: juntar ao F1
- **Concordo.** 23 de 94 runs vermelhos de 26/11 só por ela (24%, `medido` pelo estudo de 26/11, um único dia), e confere só que o parecer existe e aprova. Com o parecer como status do commit, o próprio status faz o papel.
- **O que quebra se sair antes do F1:** o merge deixa de exigir parecer no servidor; o hook local (item 1) também ainda existe, mas só local. Por isso este item **acompanha o 1**: nunca tirar um sem o outro estar coberto pelo F1.
- **Risco de tirar (junto com o F1):** baixo. Observação: "24% dos runs vermelhos" é de um dia; uma amostra de uma semana confirmaria (hoje, uma amostra de 94 runs não permite percentil).
- **Para o dono:** "O check de pareceres do CI some junto com o F1, porque o status do parecer faz o mesmo trabalho."

### 8. CI suíte python 3.14 (5 partes) e a suíte repetida no envio à `develop`
- **Concordo, com a ressalva do uso real.** Duplicam a 3.12; nenhuma evidência de defeito só da 3.14 (`lacuna` do aq, e eu não achei nenhuma). Com F6 o CI do PR roda a suíte uma vez; fica instalação e fumaça na 3.14.
- **O que quebra se sair:** defeito que só aparece na 3.14 passaria para a `develop` e só seria visto por quem usa essa versão. Como o aq mede que não há nenhum caso, o custo é teórico. A fumaça e a instalação na 3.14 cobrem a quebra grossa.
- **Risco de tirar:** baixo a médio (depende de qual Python os projetos usam: se for só 3.14, o risco sobe; peço ao `tech-lead` que confirme a versão mínima suportada antes de cortar). A repetição na `develop` só sai com "árvore já provada" funcionando, conferida pelo mesmo status de CI.
- **Para o dono:** "Rodar a suíte inteira uma vez só (3.12), deixando a 3.14 com instalação e um teste rápido; a repetição na `develop` sai quando a prova do PR valer para ela."

### 9. Papel só de leitura do `aq`: juntar à lista geral de comandos
- **Concordo.** 91 recusas a papéis de leitura (12 só na auditoria: `head`, `tail`, `echo`, `gh run list`...) em comandos de leitura puros; o próprio aq ficou sem medir o CI por isso. Trocar a lista própria pela geral mais `gh run list/view` não dá escrita a ninguém.
- **O que quebra se sair:** nada novo, desde que a lista geral continue sem comando que escreve.
- **Cuidado de processo:** é a única mudança em permissão de papel; que o `tech-lead` confirme que `gh run view --log` não expõe segredo (o log do CI mascara, mas conferir é barato). Conferir antes e não depois.
- **Risco de tirar:** baixo.
- **Para o dono:** "Dar ao arquiteto de IA os mesmos comandos de leitura dos outros papéis, mais a consulta ao CI; ele só lê."

## Resumo para o dono (ordem sugerida: menor risco e maior ganho primeiro)
| # | Concordo com o aq? | Recomendação final | Risco | Quando |
|---|---|---|---|---|
| 9 | sim | juntar | baixo | já |
| 6 | sim | remover o tipo "contorno" | baixo | já |
| 3 | sim | remover | baixo | com o F6 |
| 1 | sim | remover | baixo | com o F1 |
| 7 | sim | juntar ao F1 | baixo | com o F1 (nunca antes do 1) |
| 4 | sim | remover | baixo | com F2 e F6 e o arquivo de prova fora |
| 8 | sim, com confirmação da versão mínima | remover a 3.14 inteira | baixo a médio | com o F6 |
| 2 | em parte | juntar em duas etapas, mantendo caminho protegido | médio | medir 14 dias entre etapas |
| 5 | **não** | **juntar** (passa na sessão do Forge, recusa nas de projeto), não remover | médio se removido | depois do `tech-lead` confirmar o hook |

Dos 9: 7 concordo, 1 em parte (item 2), 1 discordo (item 5). Nenhum deve sair antes de a ressalva 1 estar resolvida para os itens 1, 2, 5 e 6 (o escape precisa estar sendo registrado). Medida de sucesso e de reversão: as do aq (recusas por dia de 301 para menos de 75; escape ligado a controle tirado volta o controle), com a trava de que o registro de escape exista.

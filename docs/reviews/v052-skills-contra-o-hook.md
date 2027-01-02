---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-skills-contra-o-hook
commit: 17ccd46ea99828727e85a476feaaefba523aa5db
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, ordem de gravação das skills conferida pelo hook (PR 2094, E900.1783; revalidação)

- ci: 17ccd46ea99828727e85a476feaaefba523aa5db verde

Delta lido: `be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6..17ccd46ea99828727e85a476feaaefba523aa5db`, três commits, dois arquivos: o teste e o fragmento.

## Achados
- A1 (recomendado) tests/test_skills_contra_o_hook.py:56 · a frase é cortada em "; " também dentro das crases: em "grava `a; b` em `.gitignore`" o caminho não sai em lista nenhuma. Nenhum caso no texto de hoje. Sugestão: não cortar dentro das crases ou escrever o limite na docstring
- A2 (recomendado) tests/test_skills_contra_o_hook.py:52 · pasta que é link logo dentro de `skills/` não é seguida, mas também não sai na lista: a busca nem entra nela. Nenhum link versionado hoje em agents, skills ou stacks. Sugestão: listar também a pasta que é link

## Sondas
- S1 · os 6 testes do módulo no head · espera: verdes · obtido: OK em 0,1 s, 16 ordens conferidas e 147 caminhos não conferidos
- S2 · "O QA grava em `.gitignore`", leitor de antes e de agora · espera: antes some, agora sai como não conferido · obtido: antes em lista nenhuma, agora não conferido
- S3 · leitor de antes e de agora sobre o texto real · espera: nada perdido · obtido: as mesmas 16 ordens, 79 para 147 não conferidos, nenhum dos 79 perdido, e `.gitignore` de skills/qa-testing/SKILL.md:43 na lista
- S4 · todo trecho entre crases com cara de arquivo, em frase que fala de gravar, no texto real · espera: em uma das duas listas · obtido: nenhum fora delas
- S5 · teste do repositório sem `skills/` e, à parte, sem `agents/` · espera: falha · obtido: falha nos dois, com a pasta na mensagem
- S6 · ordem proibida com ESC na frase, numa cópia das pastas · espera: reprova, com a lista e sem ESC cru · obtido: reprova, 150 linhas, sem ESC cru, com "cite-o logo antes do verbo"
- S7 · "O `tech-lead` confere e o dev grava em `docs/reviews/x.md`" · espera: não conferido · obtido: não conferido (antes, ordem do tech-lead)
- S8 · a mesma frase com "o dev depois grava", "quem testa grava" e "um dev grava" · espera: o limite escrito na docstring · obtido: as 3 ainda lidas como ordem do tech-lead
- S9 · "grava `a; b` em `.gitignore`" · espera: não conferido · obtido: em lista nenhuma (A1)
- S10 · junção simulada com a `develop` em c5ed6a38467ef296cdba5437039659c6db1e80c9 · espera: sem conflito · obtido: sem conflito, e nada mudou lá em agents, skills, stacks ou hooks
- S11 · link em 4 lugares: arquivo quebrado em skills/, a própria skills/, uma pasta em stacks/ e uma pasta em skills/ · espera: não lido e listado · obtido: nenhum lido; os 3 primeiros listados, a pasta em skills/ não (A2)

## Parecer
**Aprovado**, com duas recomendações novas, as duas sem caso no texto de hoje.

afrouxamento real: não. O delta só mexe no teste novo deste PR e no fragmento. Nenhuma ordem deixou de ser conferida no texto de hoje, o piso ficou mais exigente e nenhum caso de teste saiu. Nenhuma linha de hook, de política ou de `tests/config.json` muda.

### O que foi pedido na volta
| Pedido | Situação | Prova |
|---|---|---|
| Bloqueante do QA: caminho não reconhecido some | resolvido | S2, S3, S4; teste novo com 10 casos |
| Piso por pasta (A1 da 1.ª rodada) | resolvido | S5: 10 em `agents/`, 1 em `skills/` |
| Lista só na falha (A2 da 1.ª rodada) | resolvido | S1 e S6: no verde, uma linha |
| Mensagem que ensina a saída (A3 da 1.ª rodada) | resolvido | S6, e o teste confere o texto |
| Controle de terminal | resolvido | S6 e o teste com ESC e U+202E |
| Link não seguido | resolvido | S11: nada de fora é lido; falta só listar a pasta que é link em `skills/` (A2) |
| Papel atribuído errado | em parte, com o limite escrito | S7 e S8 |

A 1.ª rodada deste papel não tinha bloqueante.

### O papel atribuído errado basta assim?
Basta para este item. O caso que o QA provou está fechado e tem teste. O que resta é a palavra entre o sujeito e o verbo, limite escrito na docstring e na descrição do PR, e o sujeito colado ao verbo sem "o" ou "a" ("um dev grava"), que o exemplo da docstring só sugere. Em `skills/`, a única ordem conferida hoje nomeia o `qa-engineer` corretamente. Fechar o resto pediria analisar a gramática da frase, um custo maior que o ganho.

### O que fica à vista
- **Piso de `skills/`:** é 1, e hoje há exatamente 1 ordem, em `skills/qa-testing/SKILL.md:27`. Reescrever aquela frase pode deixar o teste vermelho. É o aviso pedido, e a falha diz a pasta.
- **`stacks/`:** continua sem piso, porque nenhuma ordem de lá é clara hoje; a descrição do PR o diz.
- **Os 68 a mais na lista:** a maior parte é comando ou citação, não ordem. Como só aparecem na falha, não atrapalham.

### Testes e CI
- CI do head: as 10 partes da suíte, a instalação, a catraca e a mutação das specs do diff verdes. Pendentes, só os dois status que esperam os pareceres.
- Aqui rodei só o módulo do item e as sondas, sem suíte nem mutação.

## Histórico: 1.ª rodada
Aprovado em `be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6`, em 2027-01-01 (E900.1767). O texto daquela rodada:

Lido: o diff inteiro contra a base (`f55cc27c22776c2b9ffaca273d1cb906e4e97810`), 2 arquivos novos, o teste e o fragmento. Também a função `escrita_barrada` do hook, a política em `hooks/conformidade.json`, as 16 ordens conferidas e os 79 caminhos não conferidos.

### Achados da 1.ª rodada
- A1 (recomendado) tests/test_skills_contra_o_hook.py:83 · o piso de 10 é do total, e só 1 das 16 ordens vem de `skills/`: sem nenhuma ordem de `skills/` restam 15, e o teste segue verde sem aviso. Sugestão: um piso para `agents/` e outro, de ao menos 1, para `skills/`
- A2 (recomendado) tests/test_skills_contra_o_hook.py:81 · a lista dos 79 sai em toda rodada verde (80 linhas com a contagem) e a maior parte não é ordem de gravação. Sugestão: no verde, só a linha da contagem; a lista inteira quando o teste falha ou quando pedida
- A3 (recomendado) tests/test_skills_contra_o_hook.py:64 · frase correta com proibição sem "não", sujeito sem nome de papel ou caminho só lido reprova à toa. Sugestão: a mensagem dizer que, se a ordem está certa, basta citar o papel que grava logo antes do verbo

### Sondas da 1.ª rodada
- S1 · os 4 testes do módulo no head · espera: verdes · obtido: OK em 0,23 s, 16 ordens conferidas e 79 caminhos não conferidos
- S2 · skill de mentira: o `qa-engineer` grava o parecer, com o veredito, em `docs/reviews/x.md` · espera: reprova · obtido: reprova
- S3 · leitor sem a pasta `skills/`, sobre o texto real · espera: o piso acusa · obtido: 15 ordens, passa no piso de 10
- S4 · 8 frases corretas: proibição ("está proibido de", "jamais", "evite"), outro sujeito ("quem revisa grava") ou caminho só de leitura ("o defeito citado em") · espera: passam · obtido: as 8 reprovam
- S5 · segundo caminho da frase: grava em `docs/qa/x.md` e em `docs/reviews/x.md` · espera: reprova ou sai na lista · obtido: o segundo sai como não conferido
- S6 · "atualiza" e "anota" no lugar de "grava" · espera: reprova ou sai na lista · obtido: nem conferido nem listado
- S7 · o leitor sobre 284 versões de `agents/`, `skills/` e `stacks/` na `develop`, de outubro a hoje, com a política de hoje · espera: poucas recusas, todas certas · obtido: 2 frases recusadas, 1 certa e 1 por leitura errada; nenhuma nas 60 versões mais recentes
- S8 · 14 pares de papel e caminho tirados da lista dos não conferidos, perguntados ao hook · espera: nenhuma contradição escondida · obtido: os 14 aceitos, no Forge e no projeto
- S9 · junção simulada com a `develop` de hoje · espera: sem conflito · obtido: sem conflito

### Parecer da 1.ª rodada
**Aprovado**, com três recomendações.

afrouxamento real, na 1.ª rodada: não. O diff só acrescenta um teste e um fragmento: nenhuma linha de hook, de política, de `tests/config.json` ou de outro teste muda, e a suíte passa a exigir mais.

CI da 1.ª rodada: verde em `be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6`.

#### O teste copia a regra do hook?
Não. Ele lê papel e caminho no texto e pergunta a `conformidade.escrita_barrada`, num clone do Forge e num projeto. Nenhum papel nem pasta permitida está escrito no teste. Mudou a política, muda a resposta.

#### A cobertura basta para valer?
Basta como guarda de regressão, não como prova de que nenhuma instrução contradiz o hook.

- **O que pega:** a forma mais comum nos agentes, o parecer e o documento de cada papel. No histórico, o leitor acusaria a ordem antiga que mandava o `software-architect` registrar em `docs/security/`, que a política de hoje recusa.
- **O que fica fora:** quase tudo de `skills/`, com 1 ordem conferida. O nome do teste promete mais do que isso; a descrição do PR diz os números com clareza.
- **Os 79:** li todos. A maior parte é leitura, comando ou citação de arquivo. Perguntei ao hook 14 pares dos que são ordem de verdade, e ele aceita todos. Não há contradição escondida nessa amostra.
- **Verbos não lidos:** "atualizar" e "anotar" não entram nem na lista (S6). Procurei no texto de hoje e não há ordem de gravação com eles; o limite está declarado no cabeçalho do teste, por isso não virou achado.

#### A lista em stderr ajuda?
A contagem ajuda; a lista inteira, não. Num verde ninguém a lê, e ela mistura poucas ordens reais com muitas citações. Ela serve a quem vai reescrever uma skill, e para isso basta aparecer quando pedida (A2).

#### A leitura do texto é frágil?
Um pouco, e o custo é baixo.

- **Vermelho à toa:** possível (S4). No histórico aconteceu com uma frase, que ficou alguns dias no texto: "menos ao próprio conferente" foi lido como o papel que grava. A falha mostra arquivo, linha, papel, caminho e motivo, e o conserto é pôr na frase o nome de quem grava. O PR traz critério de reversão para o caso que não se resolva assim.
- **Esvaziar sem aviso:** o piso cobre a perda grande. Não cobre a perda de `skills/` inteira no texto real (A1). O teste com a skill de mentira acusa o defeito no leitor, mas não o texto que mudou de forma.

#### Plano local
Mudança em `agents/qa-engineer.md` ou em `hooks/conformidade.json` escolhe este teste na rodada local; em `skills/qa-testing/SKILL.md`, não. O PR já o diz, e a suíte do CI o roda sempre.

#### Testes e CI da 1.ª rodada
- CI do head: as 10 partes da suíte, a instalação, a catraca, a mutação e a bateria concluídas e verdes. Só falta o parecer.
- Aqui rodei só o módulo novo e as sondas. Não rodei a suíte inteira nem mutação.

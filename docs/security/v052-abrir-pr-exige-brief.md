---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-exige-brief
commit: 04668d84069c3799c21abd5d2d9f14f9a79505d5
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, abertura de PR exige o brief (E900.865)

A recusa sem o brief funciona; falta um cuidado na leitura da pasta de briefs.

- ci: 04668d84069c3799c21abd5d2d9f14f9a79505d5 verde

Gatilhos: ferramenta de controle do fluxo de PR

afrouxamento real: nenhum; o diff só acrescenta uma recusa e um aviso, e os dois testes existentes mudados seguem com igualdade exata, agora com o aviso novo na lista.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:273 · reproduzido: a leitura de cada brief não confere o tipo do arquivo, segue link e não tem teto; uma entrada que não é arquivo comum deixa a ferramenta presa ou consome memória sem limite. O pedido desta etapa exige o contrário

## Sondas
- S1 · entrada especial, sem escritor, com nome `a.md` em docs/briefs/ · espera: recusa com a dúvida, em segundos · obtido: presa, interrompida aos 15 s
- S2 · link `a.md` em docs/briefs/ para uma fonte sem fim, com teto de 1 GB · espera: recusa com a dúvida · obtido: MemoryError sem tratamento, rc 1

## Detalhe dos achados
**A1** · severidade baixa (disponibilidade; nenhum conteúdo lido é impresso e o PR não é criado) · esforço P · dono: tech-lead.
- Caminho: quem consegue pôr um link em `docs/briefs/` da branch, ou uma entrada especial na pasta local, prende ou derruba a ferramenta de quem abre o PR a partir daquela cópia, sem `--brief`. A leitura acontece antes de saber se o brief é da branch.
- A pasta `docs/briefs` que é ela mesma um link também é seguida (`bin/forge-abrir-pr:265`).
- Correção mínima: abrir o arquivo sem seguir link e sem bloquear, conferir pelo descritor que é arquivo comum e ler até um teto, como `_ler_regular` (`bin/forge-check:6957`) já faz; pasta que é link, link, tipo especial ou arquivo acima do teto viram dúvida, que recusa. Um teste para cada caso, com prazo.

**Conferido, sem achado**
- Trocar o pedido na chamada não contorna: a busca é só pela branch (`test_outro_pedido_na_chamada_nao_contorna`). `--brief` vazio cai na mesma busca.
- Pasta: a busca cobre a cópia principal, a da branch, a do projeto e a raiz de briefs do `forge-check`.
- Nome da branch: a chave é a branch, por desenho. Outra branch sem brief abre com o aviso de escopo não conferido, como antes deste PR.
- Nome de arquivo hostil: quebra de linha, inversão de texto e crase saem escapadas, numa linha só (sonda local).
- `Etapa:` fora do vocabulário é ignorada pela busca, mas o selo a recusa (`bin/forge-check:11224`).
- Tempo na pasta real, com mais de 16 mil briefs: duas buscas em 1,7 s.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados: `tests/test_abrir_pr_exige_brief.py` (11) e `tests/test_forge_abrir_pr.py` (77), verdes; sondas locais com `gh` falso. Suíte e mutação: as do CI.

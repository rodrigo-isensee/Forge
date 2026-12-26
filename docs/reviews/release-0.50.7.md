---
tipo: review
contrato: 1
pedido: release-0.50.7
branch: melhoria/release-0.50.7
commit: 05eccffafe1ee353c71ec7807eeb389898ebf177
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: leva da 0.50.7 contra a main (release-0.50.7 E2.1)

Lido: `origin/main..05eccffa`, com a main em 74d493495956e2a4e97bb5d8ddc4662d295e0ca0. São 75 PRs novos para a main e os commits da marca. Cada PR já tem parecer próprio; aqui se julga o conjunto. A leva até d4b56179 vem da leitura antecipada; por inteiro, agora, o código que veio depois: os dez PRs de 25/12 e a marca refeita. Este texto substitui o parecer reprovado sobre 651580df.

## Achados
- A1 (recomendado) CHANGELOG.md:22 · A entrada do salvamento da área de controle não diz que o `commit` e o `push` dela deixaram de rodar os ganchos do git (#1729). Quem tem gancho nessa área só descobre pelo corpo do PR. Acrescentar uma frase numa próxima edição das notas.
- A2 (recomendado) bin/forge_versoes.py:512 · O `git config --show-scope` só existe a partir do git 2.26. Em git anterior, a atualização para sem dizer a versão mínima; a mesma opção entrou em `bin/forge_pareceres.py:431`. Lido, não reproduzido.
- A3 (recomendado) agents/tech-lead.md:18 · O agente manda enviar o parecer; a receita `envio-de-parecer.md`, mudada no #1732, manda parar no commit. O mesmo vale para `qa-engineer.md:19`, `security-engineer.md:16` e `devops-engineer.md:18`. Alinhar os textos.
- A4 (recomendado) bin/forge-testes:1472 · Desde o #1737, o aviso da busca da base que falha traz só o código de saída, sem o erro do git; na falha de rede, a pessoa fica sem a causa. O resultado não muda: confere contra a base local e o CI confere.

## Sondas
- S1 · `forge-upgrade <worktree nova e limpa> --simular`, filtro na config do projeto, main · espera: 0 · obtido: 0
- S2 · a mesma entrada em 05eccffa, 5 projetos · espera: 0 · obtido: 0 nos 5
- S3 · a mesma entrada sem filtro, em 05eccffa · espera: 0 · obtido: 0
- S4 · `mudancas_nao_salvas` do `forge-atualizar` em 05eccffa, com filtro · espera: lista vazia · obtido: lista vazia
- S5 · S2 com só a data do arquivo mudada, e de novo depois do `git status` · espera: 2 e depois 0 · obtido: 2 e depois 0
- S6 · S2 com mudança real do mesmo tamanho · espera: 2 · obtido: 2, e o `forge-atualizar` lista o arquivo
- S7 · S2 com arquivo novo · espera: 2 · obtido: 2

## Parecer
Aprovado. Nenhum bloqueante na leva nem na marca; os quatro recomendados não seguram a versão.

### O bloqueante do parecer anterior
Resolvido pelo #1776. O projeto limpo com filtro do git na própria config volta a atualizar, como na main (S2 e S4), e a mudança real segue recusada (S6 e S7). A leitura nova só dá por intacto o arquivo filtrado com horários, inode e tamanho iguais aos do índice; na dúvida, ele conta como mudado. Fica o limite aceito: arquivo só com a data mudada é recusado até um `git status` (S5), e a entrada do `CHANGELOG.md` diz isso. O aviso do problema conhecido saiu das notas, como devia.

### Os dois pontos que o dono aceitou em 25/12 às 18:23
- **#1737, submódulo nas ferramentas de teste: é o que o corpo diz.** O `status` e o `diff` do `forge-testes` e do `forge-mutante` ganham `--ignore-submodules=dirty` (`bin/forge_apoio_testes.py`). A mudança não gravada dentro do submódulo vira aviso com o nome dele; a troca de commit segue contando. O efeito é local: o CI roda tudo.
- **#1744, guarda apagada: foi mesmo trocada.** A linha 7475 da main era o filtro `if "\t" in l`, da leitura por linha da lista do que ia ser salvo. A lista agora vem de `_preparados`, separada por NUL. O que a guarda antiga alimentava ficou mais rígido:
  - só arquivo comum passa (`bin/forge-check:7593`), no lugar de recusar dois tipos;
  - o tamanho é o do objeto preparado (`:7596`), não o do arquivo na pasta;
  - lista ou tamanho ilegível recusa (`:7521` e `:7590`), o que antes seguia calado.

  As quatro têm mutante com teste em `tests/mutantes/v052-area-limite-e-leitura.json`, e o limite exato, na `-2`. O trecho apagado tem 7 caracteres não brancos, e a isenção pede 8: por isso o `R-QA` no título.

### Os dez PRs de 25/12, juntos
- #1743 e #1737 se somam bem: a busca da base das ferramentas de teste passa a usar a rede do usuário, sem código próprio.
- #1773 muda só o aviso e o comando sugerido; #1774 só acrescenta motivo para guardar a cópia. Nenhuma recusa de apagar saiu.
- #1777 troca a lista de nomes por linha pela separada por NUL, a mesma da entrega, com três recusas novas.
- #1757, #1769, #1771 e #1772 mexem em testes, specs, guia e texto de mensagem, sem afrouxar recusa.
- As asserções tiradas de testes existentes nos dez foram lidas: acompanham assinatura, mensagem ou lista maior, e a recusa segue exigida.

### Marca (lida por inteiro)
- Contra a develop em 489e496f mudam só o `CHANGELOG.md`, as duas `plugin.json` (0.50.6 para 0.50.7), os 75 fragmentos apagados, o parecer anterior e `tests/mutantes/release-0.50.7.json`. Nenhuma linha de código.
- As 90 entradas da seção 0.50.7 são iguais às dos 75 fragmentos, e o resto do `CHANGELOG.md` não mudou (comparado por script).
- O commit de teste é só o que a mutação pediu: um mutante, da leitura da branch local em lote. Com ele, a catraca contra a main não acusa mais essa guarda, e a mutação do CI passou.

### Corpo do PR 1775
A lista traz os 75 PRs do git, sem falta nem repetição, e os 22 com o rótulo `afrouxa-regra` são os do GitHub (comparado por script). As acusações que ele descreve são as da catraca contra a main, que rodei inteira.

## Regras afrouxadas da versão
- afrouxamento real: sim

Cinco pontos, já na develop; a marca em si não afrouxa nada. O PR para a main precisa do rótulo do dono, posto depois do último push, e de `R-QA` ao lado de `R-CONFORMIDADE` no título.

| PR | Onde | O que muda | afrouxamento real |
|---|---|---|---|
| #1710 | `bin/forge-check`, `bin/forge_erros.py` | lê pedido de até 2.000.000 bytes, antes 1 MiB; volta sozinho depois de 10/01/2027 | sim, com prazo; decisão do dono de 21/12 |
| #1715 | `docs/regras/R-TETO.md`, `tests/config.json` | sai "uma de cada vez", entra "pela carga e memória"; a suíte inteira segue uma por vez | sim, no texto; decisão de 05/12, por delegação do dono |
| #1726 | `hooks/vigia.py` | avisa menos dentro de repositório aninhado registrado | sim; autorizado pelo dono em 24/12 |
| #1729 (um ponto) | `bin/forge-check` | o `commit` e o `push` da área de controle não rodam mais os ganchos do git dela | sim; sem efeito na área da fábrica, que não tem ganchos |
| #1737 (um ponto) | `bin/forge_apoio_testes.py` | mudança não gravada dentro de submódulo vira aviso no `forge-testes` e no `forge-mutante` | sim; aceito pelo dono em 25/12 |
| #1743, #1689 | `bin/forge-check`, `bin/forge_pareceres.py` | a rede e a credencial são as do usuário, não as da cópia | não; aperta |
| #1773 | `bin/forge-fechar` | texto do aviso e comando de conferência | não |
| #1713, #1723, #1734, #1735 | `hooks/_comum.py`, `pre-push`, workflows | protegidos; mesma recusa ou recusa maior | não |
| #1716, #1725, #1729 (o resto), #1739, #1744 | `bin/forge-check` | mais recusas; no #1744, a guarda trocada descrita acima | não |
| #1736, #1740, #1745 | `bin/forge-check` | leitura do git em lote, com a mesma resposta | não |
| #1721, #1731, #1719, #1766 | `bin/forge-fechar`, `bin/forge_controle.py`, testes | mais recusas; os testes seguem exigindo a recusa | não |
| #1724, #1756, #1776, #1777 | atualização, volta e abertura de PR | aceitam caso legítimo antes recusado | muda recusa; não é regra protegida |
| #1704, #1741, #1746 | `bin/forge-testes` | plano dirigido no envio local; o CI roda tudo | não é regra protegida |

A tabela do corpo bate com o diff, inclusive no #1737, no #1743 e no #1773.

### Testes e CI
- ci: 05eccffafe1ee353c71ec7807eeb389898ebf177 verde
  Run 51850409214: suíte 10/10, teto de pulados, instalação, mutação da spec do diff, passos e verificações longas em pass; catraca em pass (run 51850409128). É contra a develop.
- Catraca contra a main, `--modo regras`, rodada aqui: rc 1, o esperado sem o rótulo. Acusa sete arquivos protegidos, dois trechos da R-TETO, um teste renomeado, dois valores trocados, a subida de 41 para 43 nos pulos e a guarda do #1744. Nada fora do corpo.
- Não verificado: suíte e mutação à mão, `forge atualizar` de ponta a ponta e submódulo real.

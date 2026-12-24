---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-area-limite-e-leitura
commit: 49544236cf300a9c2d111568b9e1e2ff4f3ad731
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, E900.82 (PR 1744)

- ci: 49544236cf300a9c2d111568b9e1e2ff4f3ad731 verde

## Achados
- A1 (bloqueante) bin/forge-check:7567 · regressão reproduzida (S1): com um arquivo da raiz da área cujo nome não é UTF-8 (`corpo-*.md` em latin-1) já salvo, todo salvamento seguinte é recusado com "git add recusado (index.lock presente?)". A base salvava. Falta teste.

## Sondas
- S1 · `corpo-ação.md` com o nome em latin-1 na raiz; salvar, mudar outro arquivo e salvar de novo · espera: `área: salva` (o que a base responde) · obtido: `aviso: git add recusado (index.lock presente?); nada enviado`

## Parecer
Reprovado por um defeito só, no primeiro acréscimo fora do plano. O resto da entrega está correto e não precisa mudar.

**A1: causa e conserto.** A lista de nomes soma o que está na pasta com o que o `ls-files` devolve. Com `-z`, o nome vem sem aspas e passa pela decodificação de `_git_da_area`, que troca o byte inválido por `U+FFFD`. O nome trocado casa com a lista branca e vira um caminho que não existe, e o `git add` recusa a chamada inteira. Na base, o nome vinha entre aspas e não casava. O nome precisa estar na raiz: em `docs/`, o mesmo nome segue salvo. É caso raro, mas para o salvamento da área toda até alguém renomear o arquivo, o aviso aponta outra causa, e o critério de reversão do PR descreve essa situação. Sugestão, não testada: ignorar na lista o nome do `ls-files` que traz `U+FFFD` (o arquivo presente já vem da pasta), com a S1 como teste e um mutante para a condição.

**A ordem ficou clara?** Sim. `_preparados` lê tipo e tamanho no índice, sem abrir o conteúdo. Depois vêm, em sequência, lista não lida, atalho, arquivo grande e credencial, cada um com seu `reset`, seu aviso e sua saída. O que se confere é o que será commitado, e o arquivo grande não chega à busca. Isso fecha o A2 do review do PR 1739.

**Os dois acréscimos fora do plano cabem?** Cabem no assunto e no tamanho.
- Arquivo acentuado apagado na raiz: o defeito da base existe (a sonda mostra o arquivo ainda no índice) e o head o corrige, mas com a regressão do A1.
- Número da linha: `--inter-hunk-context=0` está certo. Sem ele, a linha de contexto não entra na conta e o aviso aponta a linha errada.

**As specs do PR 1739 seguem provando o que provavam?** Sim. O mutante da leitura que falha só acompanhou o trecho novo: `is False` no lugar de `is None` continua deixando passar a leitura que falhou, e o teste exige o aviso da busca, diferente do aviso da lista. O mutante acrescentado desliga a recusa por credencial achada. Nenhum saiu.

**As duas isenções da segunda spec.** Valem. A do commit é a condição da base com a variável renomeada; sem mudança na área, a sonda confirma que não nasce commit. A do trecho `segredos` cobre só a escolha entre dois avisos que deixou de existir. O trecho é curto, mas cada isenção serve a uma condição, e a condição nova com esse nome tem mutantes próprios.

**Guardas conferidas à mão.** As oito condições novas têm mutante, e o teste apontado cai por causa da guarda. Em três o teste cai por erro de execução, e não por um salvamento indevido: renomeado sem `--no-renames`, tamanho não lido e lista não lida em `salvar_area`. Nos três, desligar a guarda deixa um valor que a linha seguinte não aceita. A prova vale.

**Afrouxamento real: não.** Nenhuma recusa da base sumiu para o que sai da máquina; tipo, tamanho e leitura passam a recusar mais, e as asserções dos testes ficaram mais exigentes. O A1 é recusa a mais, não a menos.

**Testes e CI.** `python3 -m unittest tests.test_area_git_neutro`: 25 verdes nesta cópia. `forge-mutante --cobertura` contra a base: oito condições cobertas, duas isentas, nenhuma descoberta. Suíte e mutação não rodaram aqui: no commit revisado, as dez partes da suíte, a instalação, a bateria e as quatro specs de mutação estão verdes no CI.

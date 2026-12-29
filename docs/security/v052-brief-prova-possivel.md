---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-prova-possivel
commit: 2bb3c00365b42b927343b3d7c636a3ac6e58f857
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, o brief só pede a prova possível (E900.810, PR 1962)

**Veredito:** aprovado, com duas recomendações não exploráveis.

afrouxamento real: não. No `bin/forge-check` só mudam os textos que o `brief gerar` escreve e a escolha entre eles; nenhuma função que confere, recusa ou grava mudou. O aceite da entrega no Forge já lia o CI do PR, e não os logs do autor. Um efeito indireto existe e está no A2: ele alcança só a leitura que não grava nada.

Diff lido: 452dacc90991d94bc382e593d6355266ce1d77e5..2bb3c00365b42b927343b3d7c636a3ac6e58f857.

Gatilhos: controle do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`).

- ci: 2bb3c00365b42b927343b3d7c636a3ac6e58f857 verde

## Achados
- A1 (recomendado) bin/forge-check:12735 · não explorável: a linha do envio leva a branch crua ao comando, sem a guarda `interpolacao_segura` das linhas vizinhas; já era assim na base. Quem cria a branch já tem escrita no repositório. Correção: gerar a linha só com a branch na forma fechada.
- A2 (recomendado) bin/forge-check:12334 · não explorável: a prova do parecer passa de `push` a `sha` sem sha40, e a leitura só leitura deixa de reprovar o remoto atrasado; a gravação segue exigindo o remoto. Correção: a descrição do PR e o changelog dizem que nenhum resultado muda; citar esta exceção.

## Sondas

## O que foi conferido
- **Exigência que sumiu do texto, no Forge:** os logs de mutação e de pronto do autor. A conferência que grava a entrega (`bin/forge-check:13777`) nunca os recebeu: só a forma antiga os lê (`bin/forge-check:4580`). O que ela exige segue igual: brief selado, escopo, cópia limpa no head, remoto igual ao head na gravação e o CI do PR verde (`prova_do_ci`), com os jobs do agregador um a um.
- **O que a forma nova não prova ao autor:** a mutação passa a ser a do CI, dirigida ao diff, e não a spec inteira; e um head já conferido responde `cumpriu` sem reler o CI. As duas coisas já valiam no aceite e estão ditas na descrição do PR.
- **Fora do Forge:** a prova com os logs continua, com o mesmo comando. A receita nova grava `rc=1` quando o comando falha, e o teste do PR prova que a ferramenta recusa esse log.
- **Checks de espera:** os dois status citados são os que a conferência já não contava (`FORA_DA_ENTREGA`), e o teste novo prende a igualdade. O texto não autoriza ignorar outro check; o merge segue exigindo todos.
- **Nome hostil nas linhas novas da entrega e dos logs:** gerei o brief de código e os três de parecer, no Forge e fora dele, com 14 branches hostis (separador de comando, substituição, crase, espaço, aspas, quebra de linha, opção no início, subida de pasta e chave de formato), e o de código com 4 ids de pedido hostis. Essas linhas não saem em nenhum caso; com valores válidos, saem.
- **Volta:** a linha da entrega fica atrás da mesma guarda `seguro` (`bin/forge-check:6286`). Isso foi lido, não sondado com nome hostil.
- **Segredo e caminho pessoal:** nenhum no diff.

## Detalhe dos achados
A1: severidade informativa, esforço P, dono `tech-lead`. Reproduzido pela linha de comando num repositório descartável: três branches que o git aceita (substituição, separador e crase) saem inteiras dentro do comando `git ls-remote`, e o stderr avisa que a branch está fora da forma. Nada do texto gerado foi executado. Caminho de ataque: exige escrita no repositório e que a coordenação gere o brief com aquele nome, sem ganho sobre o que essa escrita já permite.

A2: severidade informativa, esforço P, dono `tech-lead`. Com o remoto em outro commit, `conferir_provas` reprovava a linha antiga e agora responde que a prova fica com o relatório do autor. É coerente com o fluxo, em que o revisor para no commit e quem fecha a rodada envia. Na forma que grava, `recusa_da_gravacao` (`bin/forge-check:13797`) recusa o head que não é a ponta da branch no remoto.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação do diff terminaram verdes. Pendentes, só `bateria (espera parecer)` e `catraca (espera rótulo)`. Aqui rodaram os dois arquivos de teste pedidos: 18 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff e geração local de briefs com nomes hostis. A varredura de segredo não está instalada nesta máquina; o diff foi lido à mão.

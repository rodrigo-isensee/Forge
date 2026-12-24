---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 69054f293947e8c1cd986c7ffcb0b9f4acd9ce26
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, os comandos de atualizar deixam os submódulos como estão (PR 1738, E1.3707, E1.3708 e E1.3737)

## Achados
- A1 (recomendado) bin/forge-atualizar:519 · O aviso novo do `forge-upgrade` sobre submódulo em outro commit não chega a quem usa `forge atualizar`: no sucesso, da saída só se aproveita a linha `gh pr create`. A pessoa só descobre na atualização seguinte, pela recusa. Repassar a linha `atenção`. Visto na leitura.
- A2 (recomendado) bin/forge-upgrade:51 · Submódulo que só a branch de trabalho registra entra no commit da migração, sem o `.gitmodules` e sem aviso (reproduzido). O PR declara que isso já era assim. Deixá-lo de fora ou avisar.
- A3 (recomendado) bin/forge-upgrade:43 · `aninhados` repete a leitura do índice que `forge_versoes.aninhados` já faz, uma em texto e outra em bytes. Uma fonte só evita que as duas se afastem.

## Parecer
Aprovado. O código faz o que o PR descreve, e nenhum achado impede o merge.

- ci: 69054f293947e8c1cd986c7ffcb0b9f4acd9ce26 verde

Lido com `gh pr checks 1738`: suíte nas 10 partes, mutação das specs do diff, instalação e catraca verdes.

afrouxamento real: não. A linha "sem afrouxamento real" do corpo do PR é verdadeira. O `forge atualizar` recusa os mesmos casos de antes, com outro texto quando a mudança está num submódulo, e passa a recusar mais um (extensão do git-lfs na config do projeto). As cinco specs de mutante que já existiam só acompanham o texto novo das linhas, com a mesma guarda. Nenhum teste nem mapa perdeu item.

## Perguntas do brief
- **O texto dos comandos diz que os submódulos ficam como estão?** Em parte. O `forge-upgrade` diz, no aviso do fim, qual submódulo está em outro commit, que ele não entrou na branch e como voltar ao registrado. A recusa do `forge atualizar` nomeia a pasta e diz como resolver nela. A ajuda (`--help`) dos dois comandos não fala de submódulo, e o `forge atualizar` não repassa o aviso (A1).
- **Há afrouxamento real?** Não, pelo motivo acima.
- **Algum teste depende do relógio?** Não. Os testes põem no arquivo uma data fixa de 1970 só para ela diferir da guardada no índice do git, o que força a releitura. Onde o git comum pode regravar o índice, `velho()` usa um horário novo a cada chamada. Quase todos conferem antes que a isca roda no git comum, então uma montagem sem efeito falha em vez de passar calada; a exceção é `test_aninhado_de_nome_incomum_fica_fora_e_o_resto_entra`, que confere também o que entrou no índice.

## O que foi conferido
- Testes do diff rodados aqui: `tests.test_atualizar_grava_git_neutro` e `tests.test_atualizar_git_neutro`, 40 testes, verdes, no git 2.53.0.
- Montagens próprias, com a base do teste do PR: conflito no commit de um submódulo continua na lista de conflitos; depois do `forge-upgrade`, a atualização seguinte recusa com a pasta certa e volta a aceitar após `git submodule update`; e o caso de A2.
- Nenhuma migração existente mexe em submódulo, então deixá-los fora do commit não tira nada das atuais.
- Tamanho: 91 linhas em `bin/`, como o PR declara, dentro do teto.
- O mapa do `bin/forge-testes` leva os quatro arquivos ao teste novo.
- Segurança: parecer próprio do `security-engineer`, no mesmo commit.

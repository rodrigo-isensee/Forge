---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 06413348c548e44523ec8342c9c57537a817888f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, o clone usa a base de objetos conferida (PR #1488, corte C2 do COPIA-LEVE-DISCO, 1.ª rodada)

O autor é outra instância do `tech-lead`, e este review é um portão independente. Ele cobre a etapa E1.2179, sobre o head `06413348`, com base `77b03e77`.

- ci: 06413348c548e44523ec8342c9c57537a817888f verde

(`gh pr checks 1488`, run 49373987525 no head: as 10 partes da suíte, instalação, bateria (passos, python 3.14, verificações longas, pareceres, suíte verde), teto de pulados, árvore já provada, catraca e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.)

## O que foi conferido
1. **Escopo e tamanho (H1).** O diff tem 39 linhas em `bin/forge-copia` e um comportamento só: o clone da cópia usa a base de `estado()` por `--reference-if-able`, e a sombra do varrer lista essa base. O resto são testes, specs de mutante e o fragmento do changelog. São 3 commits em Conventional Commits. O segundo realinha o `de` das specs antigas à linha nova do clone (AR-12), sem mudar a guarda.
2. **Ataques do C2 (tabela do desenho, linhas 257 a 263).** Cada linha tem teste na classe `Clone` de `tests/test_forge_copia_base.py`. A referência é só a base de `estado()`, nunca o principal, outra cópia ou argumento. A base ausente, ilegível, sem `forge.conferida`, que é link ou cuja `objetos/` é link não vira referência: o clone segue como antes e avisa. A base corrompida não barra, porque o git busca no origin o que falta. O commit novo fica na cópia, o `gc` numa cópia não tira objeto da base, e o alternates reescrito na cópia não muda o veredito da sombra.
3. **Leitura do código.** A função `objetos_da_url` só extrai o caminho que o `base_de_objetos` já montava com `realpath(estado())`, sem mudar o comportamento do C1. A `base_conferida` lê a marca com `git config --file` em ambiente positivo. Com `--file`, o git não segue `include`. Na sombra, a URL vem da config do principal (`comum`), nunca da cópia, e a base entra antes de `dados` e `comum`, sem duplicata (`dict.fromkeys`).
4. **Mutantes (rodados no head).** `forge-mutante --processos 1 tests/mutantes/v049-copia-leve-6.json` deu 7 de 7 mortos (`bin/forge-copia:672`, `:844`, `:847` duas vezes, `:851`, `:967` e `:969`). `forge-mutante --cobertura --base 77b03e77` deu cob=0: toda condição mudada está declarada.
5. **Testes do item.** Rodei `python3 -E -s -m unittest tests.test_forge_copia_base tests.test_forge_copia_gc` em ambiente limpo: 37 testes, OK.
6. **Segurança.** Cito o parecer do `security-engineer` (E1.2181, `R-SEGURANCA`) sem refazê-lo. O A2 abaixo fica com ele para julgar.

## Achado do C0b (branch padrão com arquivo de 1241 MB), julgado
O `git clone` em `bin/forge-copia:969` não tem `--no-checkout`. Por isso, ele grava a árvore da branch padrão do origin antes de o `switch` levar a cópia ao ponto de partida. Reproduzi isso num remoto local com um arquivo grande na branch padrão: o arquivo aparece na árvore do clone. Com `clone -n` e o mesmo `switch --no-track -c`, a árvore sai só com o ponto pedido e o status fica limpo. O custo é transitório: o arquivo é escrito e depois apagado pelo `switch`.

Julgamento: **recomendado, não bloqueia o C2.** Há três motivos:
- O comportamento é anterior ao PR. Antes dele, o clone já fazia esse checkout e, além disso, baixava o blob para o `.git`. O C2 só melhora o quadro.
- No Forge, o efeito não aparece. O ganho no projeto só vem com o C4 (a base do origin privado). Até lá, o clone do projeto nem tem base.
- O desenho anotou o achado às 16:46. O autor já tinha começado o C2 às 15:45 e o entregou às 16:48, pelo brief 1138, que não o pedia. Juntá-lo agora poria um segundo comportamento no item (H1).

O cartão deve ser **condição do C4**, cortado antes dele. O caminho é `--no-checkout` no clone, com teste de que a árvore não recebe o arquivo da branch padrão. Os caminhos `seguir_a_branch` e `--d2` também precisam ser conferidos.

## Achados
- A1 (recomendado) bin/forge-copia:969 · Achado do C0b: o clone faz checkout da branch padrão antes do switch; o arquivo de 1241 MB do projeto vai à árvore e sai em seguida. Já ocorria antes do PR. Cartão antes do C4: `--no-checkout` com teste, conferindo seguir_a_branch e --d2.
- A2 (recomendado) bin/forge-copia:840 · A base_conferida não refaz no clone a checagem do C1 de que estado() não cruza o allowWrite. Com XDG_STATE_HOME dentro dele, o agente planta uma base com forge.conferida e objeto falso, e toda cópia a lê. Fica para a segurança julgar.
- A3 (recomendado) bin/forge-copia:912 · Depois do C2, o --desligar quebra as cópias que usam a base: o git na cópia sai 128, "fatal: bad object HEAD", até o --atualizar recriá-la. O help do --desligar não avisa (só o docstring :65). Também falta dizer como desfazer o alternates no critério de reversão.

## Sondas

## Parecer
**Aprovado.** O C2 faz o que o E1.2170 pede, com uma guarda por ataque da tabela, cada uma com teste do ramo de falha e mutante morto, e CI verde no head. Os três achados são recomendados e viram cartão depois do merge:
- O A1 é o achado do C0b, julgado acima, e entra como condição do C4.
- O A2 é a leitura da base sem a checagem de cruzamento que a escrita tem, deixada ao parecer da segurança.
- O A3 foi reproduzido com uma base removida debaixo de um clone por `--reference-if-able`: `git log` e `git status` saem 128 com `fatal: bad object HEAD`, e voltam ao normal quando a base volta ao mesmo caminho. É o sintoma que o critério de reversão do desenho cita. A sugestão é avisar no help e na saída do `--desligar` e, no critério de reversão, dizer como dissociar a cópia (`git repack -a -d` e apagar o alternates).

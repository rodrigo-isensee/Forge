---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: d3215c50fef5415bbdcff381852c8278fc06a691
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1171 (PR 2010, volta 1)

Aprovado. Os dois achados da rodada anterior estão fechados. Dos limites declarados, um ainda apaga o que é de outra criação, num caso raro, sem ganho para um atacante (A3).

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Delta lido: `bin/forge-copia`, de `f92448a1b3702a8e2f3b6e230c7290e0af70d17c` a `d3215c50fef5415bbdcff381852c8278fc06a691`, com os testes e as specs de mutação dele.

- ci: d3215c50fef5415bbdcff381852c8278fc06a691 verde

## Achados
- A3 (recomendado) bin/forge-copia:414 · não explorável: reproduzido: se outro processo do mesmo usuário usa o git puro, no mesmo destino e na branch que esta chamada acabou de criar, o desfazer toma a worktree dele por sua e a apaga. É o limite (b) do PR.

## Sondas

## Detalhe dos achados
- **A1 fechado.** Sem a pasta aberta e travada, nenhum registro é tocado (`bin/forge-copia:413`). Com ela, só conta o registro cujo `HEAD` está na branch desta chamada (`bin/forge-copia:414-415`), e na worktree o conteúdo só sai com esse registro (`bin/forge-copia:417`). Prova: os testes de `DuasNoMesmoDestino`, com recusa e com parada.
- **A2 fechado.** A comparação é com `None` (`bin/forge-copia:385` e `413`). Prova: os testes de `EntradaFechada`.
- **A3, severidade baixa.** Dono: autor do `bin/forge-copia`.
  - Condição: o outro processo precisa escolher a branch e o destino desta chamada, no intervalo entre a criação da branch e a da worktree, sem passar pela ferramenta. Pela ferramenta, a segunda criação é recusada, porque a branch já existe.
  - Por que não é explorável: quem faz isso já é o mesmo usuário e já pode apagar os mesmos arquivos. Não há fronteira de privilégio nem ganho.
  - Efeito: some a worktree do outro, com o que ele não tiver commitado.

## Respostas às perguntas
1. **O desfazer ainda pode apagar algo que não é desta chamada?** Sim, em dois casos estreitos, os limites (a) e (b) abaixo. Fora deles, nos caminhos lidos e testados, o que é de outro fica, com aviso na parada.
2. **Os três limites declarados são exploráveis?** Não. Todos exigem um processo do mesmo usuário.
   - (a) `clone`, arquivo que outro grava na pasta já aberta: sai junto na parada. Reproduzido, com a parada durante a instalação. Exige gravar na pasta de uma cópia que ainda está nascendo.
   - (b) `worktree`, mesma branch e mesmo destino: é o A3.
   - (c) parada com o registro ainda sem `HEAD`: a pasta, o registro e a branch ficam, com aviso. Simulado tirando o `HEAD` do registro. Sobra para limpar à mão, sem perda.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu, e o desfazer passou a exigir mais prova para apagar. Os dois mutantes que mudaram de teste mantêm a guarda, e há oito mutantes novos, um por condição da volta.

## Provas
- `tests.test_copia_criacao_desfaz` na cópia de revisão: 36 testes, `OK`.
- Seis sondas próprias em repositórios fictícios: as dos limites (a), (b) e (c), a segunda criação pela ferramenta e a troca de branch durante a instalação, em que tudo fica, com aviso.
- Suíte e mutação: verdes no CI do commit revisado; só segue pendente o status que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas e o teste do diff. Suíte e mutação só no CI.

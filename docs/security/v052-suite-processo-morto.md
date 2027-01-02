---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-suite-processo-morto
commit: 47881b82ba491ff5d493cc5af40b41bef9747950
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, vigia do processo pai na suíte em paralelo (E900.1867 e E900.1881, PR 2109)

Aprovado, sem achado aberto. Afrouxamento real: não. A rodada 2 revalida só o delta; a rodada 1 segue abaixo.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer exigido porque a entrega é classe C (`scripts/suite-paralela.py` é sensível na catraca).

## Achados

## Sondas

## Rodada 2 (E900.1881): delta e31be82c2f9f1f1d84abfd046f10ec46364830b6..47881b82ba491ff5d493cc5af40b41bef9747950
- **O que mudou:** só `tests/test_suite_paralela.py` (+30 -14), no teste do processo órfão. O script e a lista dos 2 mutantes têm o mesmo conteúdo da rodada 1, conferido pelo identificador de cada arquivo no git.
- **Achado anterior:** a rodada 1 não teve bloqueante. O A1, recomendado, está resolvido: o teste deixou de ler `/proc` e mede a vida dos filhos por uma trava de arquivo.
- **Passa sem ver os filhos?** Não. Cada filho prende a trava antes de gravar a marca (`tests/test_suite_paralela.py:1150`). O teste exige as três marcas (`:1175`) e a trava presa (`:1176`) antes de matar o orquestrador.
- **Cai com o vigia desligado?** Sim. O mutante M2 desliga o vigia e morreu no CI deste head, com este teste como o único que o cobre. Por leitura: sem o vigia, os filhos prendem a trava por até 60 s, e o teste espera 15 s (`:1179`).
- **Deixa processo ou pasta para trás?** Não, no caminho verde. Oito rodadas só deste teste no sandbox, todas verdes. Em duas delas contei os processos pelo caminho próprio: 3 durante, 0 depois. Nenhuma pasta sobrou nas oito. No caminho de falha, por leitura: a limpeza libera os filhos, encerra o orquestrador e espera até 30 s antes de apagar a pasta (`:1169` a `:1171`).
- **Afrouxamento real: não.** O script não mudou e nenhuma regra, teto ou controle perdeu exigência. O teste ficou mais exigente: antes acompanhava um filho e aceitava a leitura ausente como morte; agora acompanha os três e cobra a prova de que estavam vivos.
- **CI do head (run 53262165549):** as 10 partes da suíte, a instalação e a mutação do diff verdes, com M1 e M2 mortos. O módulo deste teste rodou na parte 6.
- **Limites:** o vigia não foi desligado nesta máquina; essa prova vem do CI. Nenhuma suíte completa nem mutação foi rodada aqui.

## Rodada 1 (E900.1867): head e31be82c2f9f1f1d84abfd046f10ec46364830b6
Aprovado, com uma recomendação. Afrouxamento real: não.

### Achado da rodada 1 (resolvido na rodada 2)
- A1 (recomendado) tests/test_suite_paralela.py:1152 · não explorável: o teste do órfão lê `/proc/<pid>/stat`; no sandbox, onde `/proc` é de outro espaço de pids, a leitura de um processo vivo deu FileNotFoundError, e o teste passa sem provar nada. No CI ele prova. Use uma trava de arquivo, como em tests/test_suite_partes.py:618.

### Respostas ao brief
- **O sinal 9 atinge só o grupo do próprio processo?** Sim. O vigia chama `killpg(0)` (`scripts/suite-paralela.py:317`): o alvo é o grupo de quem chama, sem número de processo que possa ser de outro. O filho nasce em sessão própria (`scripts/suite-paralela.py:665`). Na sonda, com o pai morto, caíram o filho e o neto do mesmo grupo; a testemunha, em outra sessão, e a própria sonda seguiram vivas.
- **E com o número do pai reaproveitado?** Por leitura, sem reproduzir o reaproveitamento: o número guardado só é comparado, nunca recebe sinal. O sistema devolve o pai real; morto o pai, devolve quem adotou o filho, que já vivia ao mesmo tempo que ele e por isso tem outro número. Um programa alheio que receba o número antigo não vira pai do filho.
- **Algum teste ficou capaz de esconder uma queda?** Não. O diff não toca a contagem: código de saída diferente de zero segue como erro (`scripts/suite-paralela.py:765`), e relatório ausente também. O teste do processo morto pelo sinal 9 segue reprovando, verde aqui. Trocar `os.getppid` num teste deixou de matar o processo e também de esconder a morte real do pai: na sonda, com a troca devolvendo o pai antigo, o grupo caiu do mesmo jeito.
- **`os.killpg` trocado em `tests/test_suite_partes.py:624`:** vale só no filho de brinquedo daquele teste. Quem encerra o grupo no estouro do prazo é outro processo, com a função original, e é isso que o teste mede.
- **Afrouxamento real: não.** Nenhuma regra, teto, teste ou controle perdeu exigência; o vigia segue encerrando o órfão e ganhou teste e mutante próprios.

### O que foi conferido
- Quatro testes no head revisado, verdes aqui: os dois novos, o do envio com processo morto e o do estouro do prazo sem `/proc`.
- CI do head revisado (run 53259612592, primeira tentativa): as 10 partes da suíte, a instalação e a mutação do diff verdes, com os 2 mutantes mortos. Nos logs de 9 partes, todos os processos saíram com 0 e nenhum morreu por sinal.

### Limites
- O log da parte 9 não pôde ser lido, porque a rodada tinha sido reaberta para a etapa dos pareceres; dela vale o resultado verde do check.
- A queda original não foi reproduzida aqui; a medida do autor está no PR.
- Nenhuma suíte completa nem mutação foi rodada nesta máquina.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas só com processos iniciados por elas e o CI; nenhuma varredura adicional foi rodada.

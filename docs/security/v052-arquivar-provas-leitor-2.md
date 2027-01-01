---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-leitor-2
commit: 21d83163ec98dc0d2b78cb0812ba09d5704d35f9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, provas arquivadas nos leitores fora do forge-check (E900.1237, PR 2024)

**Veredito:** aprovado para a `develop`, com a mesma condição de versão da parte 1: este corte e o corte 2 (E900.920, PR 2025) só saem juntos. Nenhum bloqueante; uma recomendação.

- afrouxamento real: sim, até o corte 2 entrar. O hook `agentes` passa a encerrar agente, e `voltas`, `metricas` e o placar passam a contar, por prova lida da parte arquivada, que a guarda da `develop` ainda não protege.

Gatilhos: controles do Forge (hook `agentes`, `bin/forge-fechar` e `bin/forge_check_provas.py`, caminhos protegidos pela catraca).

- ci: 21d83163ec98dc0d2b78cb0812ba09d5704d35f9 verde

## Achados
- A1 (recomendado) bin/forge_check_provas.py:17 · não explorável: só a sessão que coordena escreve ali, e o mesmo hook já tinha esse custo na conferência do selo. O tempo de leitura cresce com o quadrado do tamanho de uma linha de cabeçalho, e o hook tem prazo de 10 s. Aparar o fim da linha fora da expressão.

## Sondas

## Detalhe dos achados
- **A1, severidade baixa, esforço P, dono: `tech-lead`.** Medido: uma linha de 20 mil caracteres custa 4,8 s e uma de 40 mil, cerca de 20 s; o registro legítimo de 3,3 MB em 8 partes custa 0,08 s. O custo da expressão já existia na leitura do selo, feita pelo mesmo hook no disparo; este PR a repete no pedido de cada agente ativo. Correção mínima: casar o cabeçalho sem o trecho final de espaços e aparar o nome depois, aqui e no `CABECALHO_PEDIDO` do `bin/forge-check`, que um teste mantém iguais.

## O que este PR soma ao risco da parte 1
- **Hook `agentes`** (`hooks/agentes.py:1135`): a conferida lida da parte encerra o agente. Ela ainda precisa vir depois do selo do brief dele e do início dele, e o commit tem de ser da branch dele. O encerrado sai da conta de vagas e fica disponível para retomada; nada é apagado.
- **Números** (`bin/forge_voltas.py:295`, `bin/forge_governanca.py:706`, `bin/forge-placar:155`): informam, não aprovam entrega.
- **`forge-fechar`** (`bin/forge-fechar:3037`): só muda quais commits ele busca; o veredito segue do `forge-check pr`. O leitor roda pela mesma conferência dos outros auxiliares.
- **O corte 2 cobre os cinco:** todos dependem da mesma linha de referência e do mesmo sha256. No head 28356220a2bf23dcee42c3b5f3393a92ebbe571e, a escrita à mão da referência e da parte com prova é recusada na forma comum (sondado); na `develop`, passa. Um ponto de borda da guarda foi passado ao jarvis para o review do PR 2025; ele não é deste diff.

## O que foi conferido
- **Ler fora do pedido:** nome com pasta acima, caminho absoluto, parte de outro pedido, parte por link e pasta por link: o hook recusa e mantém o agente ativo (sondado).
- **Travar a leitura:** a parte que é FIFO e a que passa do teto recusam sem esperar (sondado); a linha longa é o A1.
- **Parte inválida:** nenhum dos cinco a troca por resposta mais permissiva. O hook mantém o agente, com uma linha no `erros.log`; `voltas` diz `nao-medido`; `metricas` tira o pedido e avisa; o placar e o fechamento param.
- **Sem linha de referência:** o texto volta igual.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação do diff terminaram verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Aqui rodaram `tests/test_provas_arquivadas.py` (35 testes, verdes), a classe `ParecerCorrigido` de `tests/test_fechar_diz_o_que_houve.py` (4 testes, verdes) e as sondas próprias, em pasta descartável. O módulo inteiro do segundo arquivo não terminou em 165 s nesta máquina; vale o CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.

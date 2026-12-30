---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-erros-log-sem-link
commit: 54d1e41e4320f3853ad036b1a7be0d3e0b3376b8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, registro de erros só em arquivo comum (E900.945, PR 1985)

**Veredito:** aprovado, com uma recomendação que não bloqueia.

afrouxamento real: não. O registro passa a gravar em menos casos do que antes, e a decisão do hook não depende dele. Nenhuma guarda nem asserção de teste saiu.

Gatilhos: controles do Forge (`hooks/_comum.py`).

- ci: 54d1e41e4320f3853ad036b1a7be0d3e0b3376b8 verde

## Achados
- A1 (recomendado) hooks/_comum.py:2611 · não explorável: a conferência de nome único e a escrita são passos separados; a troca nesse intervalo só serve a quem já pode escrever no destino. Estreitar o intervalo fica para cartão.

## Sondas

## Detalhe dos achados
- **A1:** severidade informativa, esforço P, dono `tech-lead`. A guarda vale para o arquivo parado, e o teste prova isso. Com troca simultânea, a sonda mostrou que ela não é absoluta. Não há ganho para quem ataca: com a proteção padrão do sistema, criar o segundo nome já pede ser dono do arquivo de destino ou poder escrever nele. Repetir a conferência pelo nome depois de abrir reduz o intervalo, mas não o elimina. Antes desta mudança, esse caso gravava sempre.

## O que foi conferido
- **Escrita dentro da pasta:** a pasta de cima, a do registro e o arquivo são abertos em sequência, cada um a partir do anterior e sem seguir atalho (`hooks/_comum.py:2598-2608`). Com a troca simultânea da pasta de cima, da pasta do registro ou do arquivo por atalho, a sonda não gravou nada fora.
- **Troca pelo tamanho:** acontece dentro da pasta já aberta e substitui o nome antigo, sem escrever no alvo dele (`hooks/_comum.py:2605`).
- **Sem espera:** a abertura não bloqueia em arquivo especial (`hooks/_comum.py:2608`), e o registro continua sob o vigia de prazo (`hooks/_comum.py:3033`).
- **Decisão preservada:** a falha do registro é calada (`hooks/_comum.py:2841`), e a recusa é decidida e avisada fora dele (`hooks/_comum.py:3155-3158`). O teste confere o mesmo código de saída com e sem a gravação, na ação crítica, e a saída livre na ação comum sem a gravação.
- **Perda da linha:** quem controla a pasta já podia apagar ou desviar o registro; a mudança não dá um jeito novo de esconder uma recusa.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação do diff terminaram verdes; ficaram pendentes só a espera do parecer e a do rótulo. Aqui rodaram `tests/test_erros_log_arquivo_comum.py` (13 testes, verdes) e as sondas próprias, em pasta descartável.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais. Este parecer cobre só o diff do PR.

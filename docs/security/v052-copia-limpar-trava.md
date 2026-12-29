---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpar-trava
commit: 1711e3efc7ce13009024f966d17e35483941c760
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, trava do limpar e sobra da cópia aninhada (E900.777, PR 1952)

**Veredito:** aprovado, sem achado aberto.

afrouxamento real: não. O limpar ganhou uma condição a mais para apagar (a trava), e nenhum motivo para a cópia ficar saiu. A conferência depois da troca de nome, a comparação de dispositivo e inode e a remoção pelo descritor seguem iguais. As duas specs de mutação antigas só trocaram o trecho de âncora; a guarda e o teste de cada uma são os mesmos.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco de perda de trabalho.

- ci: 1711e3efc7ce13009024f966d17e35483941c760 verde

## A trava
- **Link no lugar do arquivo da trava:** a abertura não segue link (`bin/forge-copia:2195`). Com link para arquivo existente, a cópia fica e o alvo segue intacto; com link sem alvo, a cópia fica e nada é criado. Pasta no lugar do arquivo: a cópia fica.
- **Trava deixada por processo morto:** o sistema a solta. Com o dono vivo, o limpar recusa; morto à força, a mesma cópia sai na chamada seguinte.
- **Sem a trava, nada é apagado:** a recusa vem antes do apagar (`bin/forge-copia:1884`), com saída 2. A cópia é relida já com a trava na mão, então o que mudou entre a consulta e a trava a segura.
- **Trava que ainda não existe, no sandbox:** a criação falha e o limpar recusa, com o que fazer no motivo. É a falha para o lado seguro: custa uma limpeza pendente, nunca uma cópia. Com o arquivo já criado, a abertura só para leitura e o modo dividido funcionam no sandbox.
- **Modo dividido:** dois limpar juntos não apagam um a cópia do outro: a troca de nome é atômica e a pasta movida tem de ser a conferida.

## A sobra e o que fica fora da cópia
- **Nome já ocupado no `.lixo/`:** a troca de nome falha, a cópia fica no lugar e as pastas alheias seguem intactas.
- **Nome original ocupado na volta:** a cópia volta à pasta de origem com a época no nome; o conteúdo alheio e o escrito na janela seguem lá.
- **`.lixo/` que é link:** a cópia fica e o alvo do link não muda.
- **Cópia aninhada parada antes da nova conferência:** a limpeza geral a devolve à pasta das cópias, não à de dentro. Nada se perde, e o texto da ferramenta diz isso. Antes, a sobra ficava onde nenhuma varredura lia.
- **Outra partição:** a troca de nome falha e a cópia fica na pasta dela.

## CI e testes
No Revisar-sha, a suíte (10 partes), a instalação, a catraca e a mutação das três specs do diff passaram; pendente só o check que espera o parecer. Aqui rodaram `tests/test_copia_limpar_trava.py` (7 testes) e `tests/test_forge_copia.py` (178 testes), todos verdes, e sete sondas próprias dos casos acima, todas com o resultado esperado.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais, só em pastas temporárias; a suíte e a mutação não rodaram aqui.

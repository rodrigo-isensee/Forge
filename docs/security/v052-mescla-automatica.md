---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-automatica
commit: fcad2563dfe1fa15ae632afb42af5afa87269e22
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, junção automática na develop (PR 2034, volta 1, E900.1355)

Aprovado: os dois bloqueantes e as recomendações A3 e A4 da rodada anterior estão corrigidos, com a sonda refeita. Lido só o delta `e47954c79f73ad8f4cb3c36adcc603639afe8172..4aba6741b086a37ec5e0b805ff121b48e06601e5`. O head deste parecer só acrescenta o merge da develop `09edac6ee609e39d2ae9f36a74481c164a04fc41`: o diff contra a develop tem o mesmo patch-id antes e depois.

- ci: fcad2563dfe1fa15ae632afb42af5afa87269e22 verde
- afrouxamento real: não. O delta só acrescenta condições de parada; a ferramenta segue desligada e nada a chama.

## Gatilhos
Gatilhos: controles do Forge

## Achados
- A5 (recomendado) bin/forge-fechar:3560 · não explorável: desligada, a ferramenta não junta. Com o registro impossível de gravar, a junção acontece e só sai um aviso. Condição para ligar (RB11): provar antes da junção que o registro se grava
- A6 (recomendado) bin/forge-fechar:3277 · não explorável: quem roda a opção já pode abrir o PR à mão. Desligada e sem PR aberto, ela o abre antes de ler o botão. Condição para ligar: ler o botão também no início
- A7 (recomendado) bin/forge-fechar:3279 · não explorável: desligada, a ferramenta não junta. A opção interna de repetição, dada à mão, pula a trava global (RB7). Condição para ligar: só pular quando o processo pai tem a trava

## Sondas

## Detalhe dos achados
Sondas com servidor e `gh` falsos e HOME de teste, no script do head `4aba6741b086a37ec5e0b805ff121b48e06601e5`, igual ao deste head.

- **A1 fechado:** `bin/forge-testes:309` voltou ao texto da develop; o `tests/test_plano_roda_o_teste_certo.py` passa inteiro.
- **A2 fechado:** `bin/forge-fechar:3174`. Parecer de devops reprovado para na elegibilidade, no passo 6 quando muda depois dela, e no empate de horário com um aprovado. Status de outra conta não segura nem aprova.
- **A3 fechado:** `bin/forge-fechar:2226`. Contam como desligado: link simbólico, pasta, fila nomeada, arquivo de outro usuário, byte nulo, texto sem a quebra de linha e quebra de linha de outro sistema.
- **A4 fechado:** `bin/forge-fechar:3201`. A develop que anda depois do passo 2b para a junção, com ou sem arquivo em comum e com o CI dela vermelho.
- **A5, A6 e A7:** severidade baixa, fora deste corte de propósito; vão com o RB10 e o RB11 ao corte que ligar a ferramenta. Dono `devops-engineer`.

**Releitura sem espera:** `bin/forge-fechar:3190` repete a conferência dos checks com prazo zero. Check que falhou, que ficou pendente ou que sumiu para na hora, sem junção. Não abre janela nova: a mudança entre a última leitura e a junção já existia e ficou menor. O que resta são as leituras seguintes da própria função; o head segue preso pelo servidor, a develop não.

**Hard link:** conta como arquivo comum e liga, se o dono e o conteúdo conferem (reproduzido). Aceitável: criar esse nome exige escrever na pasta do próprio usuário, e quem escreve nela já pode gravar o botão. O desligar por `rm` continua valendo, porque tira o nome que a ferramenta lê.

**Mutação:** as sete partes do CI neste head terminaram verdes, inclusive as duas desta entrega (`tests/mutantes/v052-mescla-automatica.json` e `tests/mutantes/v052-mescla-automatica-2.json`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. O log completo do CI não foi lido (destino de rede não liberado); valeu o estado dos checks. Nenhum workflow mudou.

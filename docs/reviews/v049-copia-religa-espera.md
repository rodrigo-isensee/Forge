---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-religa-espera
commit: d8848427f9af5e009a4b6269f16b0a918468edbe
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, o `--instalar` volta a criar a espera de dependências (PR 1831, E1.4072)

## Achados
- A1 (recomendado) bin/forge-copia:630 · O .gitignore vazio, deixado por processo morto entre criar e escrever, não se conserta: em deps-espera nenhuma espera nasce mais; em deps, toda rodada sai 1 e nada promove no projeto até alguém apagá-lo. Falha para o lado seguro. Sugestão: escrever à parte e só então dar o nome.
- A2 (recomendado) tests/test_forge_copia_deps.py:2238 · O teste renomeado deixou de cobrir duas esperas da chave junto da sobra, e nenhum teste cobre a sobra que não sai. Sondei os dois, e o código acerta. Sugestão: dois casos de teste, para a proteção não depender desta leitura.

## Parecer
Aprovado, com dois recomendados que não seguram o merge. Li o diff inteiro de `cf726a3ff` a `d8848427f`, com o desenho do corte ao lado. Quem revisou não escreveu o código.

### Este PR afrouxa regra de verdade? NÃO
A regra a guardar é: só vira âncora a lista que a própria rodada conferiu. Ela continua inteira. O que mudou foi a recusa da chave por causa de uma sobra, que era o defeito a corrigir. A catraca está certa em pedir a decisão, porque três asserções saíram. O rótulo é do dono; este parecer não o aplica.

| Teste que a catraca aponta | O que o antigo protegia | Perde-se algo? |
|---|---|---|
| `test_p2_8_morte_depois_da_ancora_nova` | a sobra de uma rodada morta não é reusada, e a chave é recusada | **Não.** O novo troca o conteúdo da sobra antes da rodada e exige que a âncora seja a lista conferida. Só a recusa saiu |
| `test_destino_que_e_link_nao_e_seguido` | a sobra que é link não é seguida | **Não.** O outro lado continua conferido como vazio; sai só o nome do link. Os outros três links do teste seguem recusados |
| `test_novo_preso_deixa_a_ancora_e_o_seco_diz_igual`, hoje `test_novo_preso_sai_e_a_ancora_orfa_da_lugar` | com a sobra e duas esperas, a âncora fica e a prévia diz o mesmo que a execução | **Proteção, não; cobertura, um pouco.** O novo usa uma espera só. Sondei com duas: saídas iguais, uma promoção, nenhuma espera restante (A2) |

Rodei a asserção antiga dos dois primeiros contra o código novo: as duas falham só porque a chave agora promove.

Fora da catraca, `test_seco_preve_o_que_ja_existe` perdeu os casos da sobra, cobertos por `test_a3_1_a_sobra_da_ancora_nova_nao_trava_a_chave` em quatro formas. A espera que agora nasce com só o modelo ou só a âncora não entra em uso sozinha: a promoção ainda recusa o modelo sem âncora e a âncora que difere.

### A espera nunca nasce de cópia pela metade: confirmado
A espera só é criada depois que todos os comandos de instalação saem com 0, e o `registro.json`, gravado por último, é o que a torna completa. Sondas em pasta descartável:

| Caso | Resultado |
|---|---|
| a instalação falha no meio | sai 1, nenhuma espera |
| o primeiro comando passa e o segundo falha | sai 1, nenhuma espera |
| processo morto durante a instalação | nenhuma espera |
| processo morto durante o clone para a espera | sobra uma espera sem registro; a rodada não a promove, e a cópia seguinte cria outra, que é promovida |
| a sobra que não sai na limpeza | a chave é recusada; nem âncora nem modelo nascem |

A instalação que sai com 0 e veio incompleta é recusada na promoção, com teste que já existia.

### A spec `v049-copia-selar-diz-certo.json`
A saída do mutante está certa: ele alterava a linha em que a prévia recusava pela sobra, e essa linha não existe mais. A regra nova da prévia (`bin/forge-copia:1021` e `:1026`) tem três mutantes próprios em `tests/mutantes/v049-copia-religa-espera-2.json`. O mutante do modelo que já existe aponta para a linha nova, com a mesma guarda e o mesmo teste.

### Checklist
- **Um comportamento.** Religar a espera e não deixar a chave presa andam juntos: sem a segunda parte, a primeira promoção interrompida anularia o ganho.
- **Tamanho.** 66 adições e 24 remoções em `bin/forge-copia`, o único arquivo de código: 90 linhas, dentro do limite de 150.
- **Desenho.** `.gitignore` antes do conteúdo e sem seguir link, a rodada pula só esse nome, e o interruptor de reversão ficou. A promoção pelo atalho, que devia vir antes, já está na base.
- **Quem chama.** O atalho lista a pasta das esperas sem os arquivos ocultos, então o `.gitignore` novo não dispara rodada à toa.
- **Testes.** `tests.test_forge_copia_deps` na minha cópia: 164, OK.
- **Mutantes.** Li o log dos seis jobs do CI: 40 mutantes, todos mortos, 24 deles deste PR.
- **Não verificado aqui:** a promoção num projeto real e o ganho de disco medido pelo autor. O corpo do PR já pede a medida real antes da `main`.

- ci: d8848427f9af5e009a4b6269f16b0a918468edbe verde
Do `gh pr checks 1831`: tudo concluído e verde, fora a `catraca`, que espera o rótulo, e a `bateria`, que espera os pareceres.

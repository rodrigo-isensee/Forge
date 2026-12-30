---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-diz-a-causa
commit: 61c949db722c2e1681f1eb2612ba1d1893133c1b
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052 E900.933 (PR 1983, a catraca diz a causa da recusa)

Gatilhos: controle do Forge (`tests/catraca.py`).

## Afrouxamento real
afrouxamento real: não. Contra a develop (base c21712d93), só muda texto de saída: nas 567 comparações abaixo, o código de saída foi sempre o mesmo e nenhuma linha que saía deixou de sair. O rótulo é pedido só porque `tests/catraca.py` é arquivo protegido.

## Respostas
Rodei a catraca da base e a do head sobre os mesmos repositórios descartáveis: 21 mudanças, 10 títulos e 4 estados do rótulo (sem rótulo, do dono, de outra pessoa, do dono antes do último push), 567 pares. As mudanças com arquivo fora do UTF-8 ou nome hostil, e a sem violação, rodaram com 3 dos títulos. Cada mudança rodou também uma vez nos modos `pr-texto`, `pareceres` e `degrau`.

1. **Alguma violação que barrava passa a liberar?** Não. Saída 1 seguiu 1 em 476 pares, a espera (3) seguiu 3 em 20 e a 0 seguiu 0 em 71. A linha nova entra numa lista à parte (`tests/catraca.py:2895`), que não conta no código de saída (`:2936`); quem recusa a regra fora do título segue sendo a linha de antes (`:2896`).
2. **E o arquivo fora do UTF-8?** Segue recusado com saída 1. A leitura levanta a mesma exceção (`:84`), e só a linha de comando a traduz (`:2953`). Nos 122 pares em que a base quebrava com o rastro de erro, o head deu uma linha só, sem rastro e sem o conteúdo do arquivo.
3. **Título ou nome de arquivo hostil altera a saída nova?** Não. Do título só entram na conta os IDs no formato de regra, e a linha nova mostra os IDs das violações, nunca o texto do título. O nome do arquivo passa por `neutralizar` (`:2016`): quebra de linha, retorno de carro, crase, caractere invisível e nome longo saíram numa linha só, sem comando do CI.
4. **A mensagem ensina a contornar a trava?** Não. A da regra fora do título manda corrigir a violação ou declarar a regra e pedir o rótulo ao dono (`:195`); declarar sem o rótulo do dono continuou barrado. A do UTF-8 diz que o rótulo não a libera (`:188`). A violação que o rótulo não libera fica fora da marca sugerida (`:2893`), inclusive quando vem junto de outra que ele libera.
5. **Quem lê a saída da catraca muda de decisão?** Não. O `bin/forge-abrir-pr` chama o `main` e segue recebendo a exceção; o `bin/forge-testes` já trata como vermelho a linha com a marca do que o rótulo não libera; o anotador do CI só informa.

## Diff inteiro
Li os quatro arquivos. Nada fora do que a etapa pede; nenhum teste nem asserção existente saiu.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 9 testes de `tests/test_catraca_mensagens.py`, OK, e a comparação acima. Não medido: a mensagem nova no CI real, que roda a catraca da base e só a mostra depois da entrada. Suíte e mutação da spec: só no CI, verdes. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: 61c949db722c2e1681f1eb2612ba1d1893133c1b verde

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-base-em-uso
commit: 9a2dba11d0c98175170def817574c491624bff4c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.817 (PR 1961)

**Veredito:** aprovado, com três recomendados de severidade baixa, a corrigir antes do merge. O `--desligar` não apaga a base enquanto uma cópia, dentro de onde ele procura, ainda lê dela; nada fora da base e da sobra dela é apagado, movido ou executado.

Gatilhos: nenhum da lista da R-SEGURANCA.

afrouxamento real: não. O `--desligar` ganha uma recusa antes do único trecho que apaga, e nenhuma guarda, trava ou asserção de teste sai; a lista do mapa de testes só cresce.

- ci: 9a2dba11d0c98175170def817574c491624bff4c verde

## Achados
- A1 (recomendado) bin/forge-copia:2766 · reproduzido: `vistas` guarda só o caminho corrente, e a mesma pasta é relida por cada caminho. Cópias que se citam entre si: 6 dão 1964 leituras, 7 dão 13708, 8 dão 109610 (24 s), com a trava da base na mão. Visitar cada pasta uma vez só.
- A2 (recomendado) bin/forge-copia:2779 · reproduzido: o texto do erro sai cru. Nome de cópia com quebra de linha ou caractere de controle, com o `.git` fora da forma ou FIFO no alternates, põe linha forjada na recusa. O nome já sai por repr; falta o erro, aqui e na linha 2788.
- A3 (recomendado) bin/forge-copia:2738 · reproduzido: a recusa aparece fora do sandbox e manda rodar git na cópia, sem dizer onde. O `fetch` da receita roda programa citado na config da cópia, que o agente escreve. Dizer no texto: rode dentro do sandbox, nunca no terminal de fora.

## Sondas

## Detalhe dos achados
Os três têm a mesma origem: algo que escreve na pasta das cópias, de dentro do sandbox. O dono dos três é o autor do PR (tech-lead), com esforço P.

- **A1, baixa.** O ganho de quem ataca é só atrapalhar: o comando não termina e, enquanto roda, o `--atualizar` recusa pela trava. Interromper solta a trava, e a base segue inteira. Correção mínima: um conjunto de pastas já visitadas por cópia, no lugar da tupla do caminho. Uma pasta já visitada sem achar a base não precisa ser relida, e o erro de leitura continua subindo na primeira visita. O mesmo ajuste não encurta a corrente em linha: com 1100 pastas, o comando sai por `RecursionError`, sem recusa escrita, e a base segue; se a volta trocar a recursão por uma pilha, isso some junto.
- **A2, baixa.** A recusa traz uma receita que a pessoa segue, e uma linha forjada se mistura a ela. Correção mínima: `{str(erro)!r}` nas linhas 2779 e 2788, que cobre as mensagens das linhas 480 e 2750, com um teste de nome com quebra de linha nos dois casos.
- **A3, baixa.** O próprio comando não roda git na cópia, só lê arquivos, e o git da base usa ambiente fechado; a receita leva a pessoa a fazer à mão o que o código evita. Exige que ela rode a receita fora do sandbox, numa cópia adulterada. Correção mínima: uma frase no `SOLTAR` dizendo que os comandos `git -C` são para a sessão dentro do sandbox. O caminho do `limpar` não muda.

## O que foi conferido
- **Alternates hostil:** o conteúdo só vira caminho a comparar (`bin/forge-copia:2755-2766`), nunca comando. FIFO e link no lugar do arquivo não prendem nem são seguidos (`bin/forge-copia:477-480`), e o que não se lê conta como dependente. Na sonda com texto de comando no alternates e no nome da cópia, nada rodou e a pasta citada ficou igual.
- **Link e laço:** a procura olha o link para pasta, mas não desce nele (`bin/forge-copia:2792`); link que volta à pasta das cópias e alternates em ciclo de duas terminam.
- **O que se apaga:** só a base e a sobra `.novo` dela (`bin/forge-copia:2854-2856`), com o caminho tirado da pasta de estado e da URL, nunca da cópia. Na recusa, nem a sobra sai.
- **A janela entre a procura e a remoção:** um clone que comece depois da procura não é visto, porque o clone não pega a trava da base. O `--help` declara o clone em curso. Antes do PR o intervalo era qualquer momento; agora é o da procura até a remoção, e o dano é numa cópia recém-nascida, que se refaz do origin.
- **As travas:** o `--desligar` pega só a da base; o `varrer --apagar` pega a da limpeza e tenta a da base sem esperar (`bin/forge-copia:2524`); o `limpar` pega a da limpeza no modo dividido. Nenhum espera pelo outro, então não há como um prender o outro. O teste do PR prova os dois sentidos.

## CI e testes
No head revisado, a suíte em 10 partes, a instalação, a catraca e as três specs de mutação do diff estão verdes. Aqui rodaram só `tests/test_copia_base_em_uso.py` (12 testes, OK) e cinco sondas próprias, com base e pasta de estado descartáveis.

Uma dessas sondas, na primeira versão, chamou a procura sem a pasta fictícia e leu a pasta real das cópias. Foi só leitura, sem apagar nem escrever; a sonda foi corrigida e repetida, e os números do A1 são da versão corrigida.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; a varredura de segredo não está instalada aqui.

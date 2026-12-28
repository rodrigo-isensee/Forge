---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-casa-das-deps
commit: bd02413a510b73888e6864191fde9836c67ba808
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, a cópia em subpasta usa a mesma casa de dependências (PR 1893, E1.4211)

**Aprovado, sem achado no que mudou.** A casa das dependências não sai da área do projeto e não é a de outro projeto. O caso da cópia criada dentro da pasta de descarte pode perder trabalho, mas já existia antes deste PR e fica para um cartão próprio.

- ci: bd02413a510b73888e6864191fde9836c67ba808 verde

afrouxamento real: não. O diff só troca a conta que acha a casa (`bin/forge-copia:220`). Continuam iguais a recusa de destino fora da pasta das cópias, a recusa de link, a conferência do modelo contra a âncora e a trava da selagem. O mutante realinhado em `tests/mutantes/v049-copia-selar-seco-6.json` guarda a mesma condição e segue morto no CI.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief.

## Achados

## Sondas

## O que foi conferido

A casa sai da pasta onde o comando roda, pela mesma função que decide se o destino é aceito (`bin/forge-copia:220` e `:276`). Por isso, a cópia aceita e a casa dela são sempre do mesmo projeto. Sondas em projetos descartáveis, com A e C independentes:

| Caso | Destino | Casa |
|---|---|---|
| comando na raiz de A, numa subpasta de A ou por um link para A | aceito | a de A |
| comando dentro de uma cópia de A | aceito | a de A |
| de A para a pasta das cópias de C | recusado | nada nasce |
| subpasta de A que é link para a pasta das cópias de C | recusado | nada nasce |
| pasta de controle, ou pasta das cópias, que é link para a de C | recusado | nada nasce |
| destino com `..` | recusado | nada nasce |

- **Link para dentro, nome de controle e cópia fora da pasta de trabalho:** cobertos pela classe `EmSubpasta`, que rodei: 5 testes, todos passaram.
- **Fora da pasta das cópias:** melhora. Antes, a cópia direto na pasta liberada do Forge punha a espera um nível acima dela.
- **Primeiro nível:** a casa é a mesma de antes, então o nome da pasta das âncoras não muda e o modelo que já existia continua valendo.

## Problema que já existia: cópia dentro da pasta de descarte

Fora do diff; não conta como achado deste PR.

- **O que acontece:** o destino `.lixo/<nome>` é aceito (`bin/forge-copia:276`). A limpeza com `--apagar` trata tudo o que está em `.lixo` como sobra de uma limpeza interrompida (`bin/forge-copia:1896`). Ela só confere se há processo na pasta, não se há trabalho sem commit ou sem envio.
- **Há perda de trabalho possível: sim.** Num projeto de teste meu, duas cópias com arquivo sem commit, em `.lixo/a` e `.lixo/n/a`, foram apagadas. A sonda simulou uma só coisa: a leitura de processos dando certo e sem processo na cópia. No sandbox, sem a simulação, essa leitura é negada e as cópias ficaram.
- **O que não se perde:** as cópias em `n1/a` e em `dono-x/a` ficaram nas duas rodadas.
- **Gravidade:** baixa. Não há atacante: alguém precisa escolher esse nome de destino, e a ferramenta não o sugere. O PR não cria nem aumenta o risco.
- **Cartão sugerido** (esforço P, dono `tech-lead`): recusar o destino que passa por `.lixo`. O teste `test_subpasta_com_nome_de_controle`, novo neste PR, usa esse destino como aceito e terá de mudar junto.

## Limites
- A limpeza de verdade fora do sandbox não foi medida; o resultado acima vem da simulação descrita.
- Não sondei a troca da pasta por link no meio da instalação; quem consegue fazê-la já escreve na mesma área.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Ferramentas:** leitura do diff, a classe `EmSubpasta` e as sondas acima, em pasta descartável. Suíte e mutação só pelo CI. Não houve varredura de segredo nem de dependência; o diff não traz dependência nova.

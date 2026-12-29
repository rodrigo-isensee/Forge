---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-base-em-uso
commit: 9a2dba11d0c98175170def817574c491624bff4c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-29
---
# QA: v052, E900.816 (PR 1961)

O `forge-copia base --desligar` não apaga a base enquanto uma cópia, onde ele procura, ainda lê dela. Sem dependente, saída, código e estado final são iguais aos da versão da base-sha. Os três achados não perdem dado nos caminhos que a ferramenta cria.

- ci: 9a2dba11d0c98175170def817574c491624bff4c verde

## Achados
- A1 (recomendado) bin/forge-copia:2739 · reproduzido: com pacote da base ausente, o primeiro caminho falha; o limpar sai 2 (bad object HEAD) e sugere permissão ou .gitattributes. A cópia fica inteira. A recusa não diz para soltar antes pelo terceiro caminho.
- A2 (recomendado) bin/forge-copia:2740 · reproduzido: em worktree de repositório fora da pasta das cópias, .git é arquivo e o .git/objects/info/alternates citado não existe. Nada se perde e a recusa continua; o texto não manda ir ao repositório dono.
- A3 (recomendado) bin/forge-copia:2792 · reproduzido: cópia atrás de link de pasta, dentro da pasta das cópias e com destino fora dela, não é vista: o --desligar sai 0 e o fsck dela sai 10. O clone da ferramenta recusa esse destino; o --help não cita link.

## Critério → teste → resultado
Sem especificação com `CA-n`; os critérios são os da etapa. `M:` é `tests/test_copia_base_em_uso.py`; `E:` é ensaio meu, descartável.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa com cópia dependente | M: dependente, outra pasta, worktree, link, principal | 1 e 2 dependentes | passou |
| O que não se lê conta | M: FIFO, aspas, byte nulo, gitdir, pasta fechada | ilegível | passou |
| Sem dependente, como antes | M e E contra o binário da base-sha | sem base, sobra `.novo` | passou |
| Primeiro caminho (`limpar`) | E: item acabado | base boa e com pacote ausente | passou com base boa; A1 |
| Segundo caminho (`repack`) | M e E: cópia com stash, índice, reflog, tag, outra branch e worktree | `.keep` na base | passou |
| Terceiro caminho (`--refetch`) | M e E: objeto trocado; pacote ausente, truncado, zerado | objeto que o origin não tem | passou |
| Tempo com muitas cópias | E: 100, 400 e 1000 cópias | 40 mil pastas fora de cópia | passou |

## Cenários e resultado real
- **Segundo caminho, ao pé da letra:** `fsck` 0, `repack -adq`, `alternates` movido, `--desligar` rc 0. Depois, `fsck`, `status` e `log --all` saem 0, e log, stash, índice, commit só do reflog e worktree ficam iguais.
- **Terceiro caminho:** nos quatro estragos, `--refetch` rc 0, `fsck` 0 antes e depois do `--desligar`, com o mesmo conteúdo. O pacote estragado, que o PR dizia não ensaiado, passou.
- **Objeto que só a base tem:** `--refetch` rc 1 e `fsck` 2; devolvido o `alternates`, `fsck` 0 e o `--desligar` volta a recusar, como o texto manda.
- **Corrente de cópias:** as duas aparecem na recusa.
- **Tempo, metade das cópias dependente:** procura 0,02 s (100), 0,10 s (400), 0,13 s (1000) e 1,22 s com as 40 mil pastas; a recusa com 500 dependentes tem 30 KB. Máquina carregada (carga de 15 a 20 em 4 CPUs).
- **Desvio meu:** a primeira medição de tempo chamou a função fora do ambiente fictício e leu a pasta das cópias real, só leitura. Os números foram descartados e a medição refeita.
- **Já no review (não repito):** a sobra sem `objects/` e a frase "segue no lugar" com a base ausente; reproduzi as duas.

## Provas
- **CI do head:** check-runs do `commit:` concluídos e verdes, com as 10 partes da suíte, a `bateria (python 3.14)` e as três specs de mutação (20 mutantes declarados). O log bruto não foi lido.
- **Cobertura da mutação:** `bin/forge-mutante --cobertura --base 452dacc9`, rc 0; as 13 linhas de guarda saem `coberta`.
- **Vermelho antes do verde** (`bin/forge-testes --vermelho`, rc 0):

```
vermelho: base=452dacc90991 head=9a2dba11d0c9 módulos=test_copia_base_em_uso (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-base-em-uso.md
contagem: não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=7
```

Os 12 passam no head. Os quatro que passam na base guardam o que não podia mudar e o segundo caminho.

afrouxamento real: não. Nenhuma guarda, asserção ou recusa sai; o `--desligar` ganha uma recusa e o mapa de testes só cresce.

Não verificado: repositório nu, submódulo, clone em curso e cópia fora da pasta das cópias, que o `--help` declara fora.

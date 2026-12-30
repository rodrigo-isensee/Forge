---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: 7e47f17f150b4cd13039dbf2d360466eacf8ce41
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, ensaio da limpeza e parada da ferramenta de cópias (E900.1007, PR 1993)

Reprovado por um defeito: a parada no meio do checkout deixa a cópia pela metade. O ensaio sem gravação e a parada sem processo vivo passaram.

- ci: 7e47f17f150b4cd13039dbf2d360466eacf8ce41 verde

afrouxamento real: não. O que decide se uma cópia sai não mudou: ensaio e rodada real deram o mesmo veredito nos cenários abaixo. A busca do PR mesclado agora não cria ref nem dispara a limpeza do git, o que é mais restrito. Nas specs de mutantes anteriores, os trechos acompanham o código novo e uma guarda passou a ser provada por outro teste; o teste antigo segue na suíte.

## Achados

- A1 (bloqueante) bin/forge-copia:2726 · reproduzido: SIGTERM só na ferramenta durante o checkout do clone deixa a cópia pela metade, e `clone` e `limpar` a recusam; na worktree, a branch criada fica e repetir falha. Na develop o checkout terminava. Requisito de E900.1007.
- A2 (recomendado) bin/forge-copia:1781 · reproduzido: SIGTERM ou SIGHUP no meio de `limpar --seco` ou `varrer --seco` deixa a pasta temporária forge-copia-seco-* no TMPDIR; o Ctrl-C a apaga.
- A3 (recomendado) bin/forge-copia:2716 · reproduzido: sinal repetido a cada 1 s reinicia o prazo e adia o SIGKILL do processo que ignora o pedido: saiu em 17,1 s, contra 3,1 s com um sinal só.

## A1: passos, esperado e obtido

Severidade média. Responsável sugerido: o autor da etapa do conserto. Ambiente: repositório, pasta de casa e `gh` descartáveis.

1. Repositório com um arquivo sob filtro `smudge` que demora 3 s (faz o papel de um checkout grande).
2. `forge-copia clone <destino> --branch melhoria/x --origem <repositório>`.
3. Durante o checkout, `kill -TERM` só no processo da ferramenta.

- Esperado (E900.1007): nada fica vivo e a cópia não fica pela metade (ou sai inteira, ou não fica).
- Obtido no head: nada vivo; a pasta fica na branch padrão, com 6 linhas no `git status` e sem os arquivos restantes. Repetir o `clone` é recusado (destino não vazio) e o `limpar --seco` também (mudança ou arquivo novo).
- Develop, mesmos passos: os processos seguem vivos (o defeito que o PR corrige), o checkout termina, a cópia fica inteira em `melhoria/x` e o `limpar --seco` a aceita.
- `worktree --branch melhoria/w`: no head o git remove a pasta, mas a branch `melhoria/w` fica no principal e repetir sai 1 ("a branch já existe"). A remoção da branch em `bin/forge-copia:437` e a da cópia em `bin/forge-copia:3119` não rodam, porque a ferramenta encerra a si mesma antes.
- Sinal no grupo inteiro (Ctrl-C ou `kill` no grupo) durante o checkout do clone: a cópia também fica pela metade. No Ctrl-C isso já vem da develop; o que o PR muda é o sinal só na ferramenta.

Sugestão de teste ao autor: o passo 3 com o filtro lento, para `clone` e `worktree`, afirmando que a cópia e a branch não ficam e que repetir o comando funciona.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o ensaio não grava nada na cópia | CT-01 | objeto, ref, config e reflog, byte a byte | passou |
| CA-2: ensaio e rodada real dão o mesmo veredito | CT-02 | cópia que sai e cópia que fica | passou |
| CA-3: parar não deixa processo vivo | CT-03 | filho, neto, quem ignora o pedido | passou |
| CA-4: parar não deixa a cópia pela metade | CT-04 | meio do clone, do checkout e da worktree | falhou (A1) |
| Lista de confirmados, linha 6 (`ls-remote` preso e SIGTERM) | CT-05 | n/a | passou: develop deixa 3 processos do git vivos, head 0 |
| Lista de confirmados, linha 8 (`--seco` grava objetos) | CT-06 | n/a | passou: develop grava 4 objetos neste cenário, head 0 |

Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem papel nem tela).

## Cenários e resultado real

Develop `d46c45daec07da909b47ef1f24f0229377bbc6d6` e head lado a lado, em pasta descartável. `bin/forge-copia` é igual na base do brief e nessa develop; `git merge-tree` da develop com o head sai sem conflito.

CT-01 e CT-02, `limpar --seco`, `varrer --seco` e rodada real, com o conteúdo comparado byte a byte:

| Cenário | Veredito (ensaio = real, nos dois lados) | Develop grava no ensaio | Head grava no ensaio |
|---|---|---|---|
| PR mesclado, branch remota apagada | sai | 1 objeto | nada |
| Commit além do PR | fica | 1 objeto | nada |
| Commit só no reflog, contido no PR | sai | nada | nada |
| PR sem a ref no origin | fica | nada | nada |
| Mudança não salva | fica | nada | nada |
| Repositório aninhado estragado | fica, mesmo motivo | 1 objeto | nada |
| Refspec de PR na config, sai e fica | sai / fica | 1 objeto e 2 arquivos de ref | nada |
| Worktree | sai | 1 objeto | nada |
| `varrer --seco --enviadas` | sai | 1 objeto | nada |
| Cadeia de alternates de 4 níveis | sai | 1 objeto | nada |
| Nome de cópia com espaço, `#`, aspas e acento | sai | 1 objeto | nada |

Na rodada real em cópia que fica, os dois lados trazem os objetos do PR; o head não cria mais as refs do refspec da config.

CT-03 e CT-04, um sinal no meio de cada comando aberto (SIGTERM, salvo indicação):

| Preso em | Vivos no head | Vivos na develop | Cópia no head |
|---|---|---|---|
| `git clone` contra origin mudo | 0 | 3 | não fica |
| `git switch` do clone | 0 | 3 | pela metade (A1) |
| `git worktree add` | 0 | 4 | pasta não fica; branch fica (A1) |
| `npm ci` do `--instalar` | 0 | 3 | inteira no git; `node_modules` parcial |
| `npm ci` que ignora o pedido | 0 (3,1 s) | 2 | n/a |
| `git config`, `status`, `rev-list`, `ls-remote` do `limpar` | 0 | 2 cada | intacta |
| `gh pr list` | 0 | 1 | intacta |
| busca do PR (`fetch`), ensaio e real; SIGTERM, SIGHUP, Ctrl-C | 0 | 1 a 2 | existe |
| `forge-check vazio` (git neto) | 0 | 2 | existe |
| `ls-remote` do `varrer --seco` | 0 | 2 | n/a |

Não sondei à mão o `cp` de blocos (modelo e espera de dependências); o `--entregues` e o teto da base ficaram com os testes do módulo.

## Testes do autor

`python3 -m unittest discover -s tests -p test_copia_ensaio_e_sinal.py`: 22 testes, OK. A suíte e a mutação são as do CI (specs do diff verdes no head).

`bin/forge-mutante --cobertura --base d3521e273d60968bb788428f89c302ac75936cfc`: rc=0, toda condição mudada tem mutante declarado.

Vermelho antes do verde:

```
vermelho: base=d3521e273d60 head=7e47f17f150b módulos=test_copia_ensaio_e_sinal (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-ensaio-e-sinal.md
contagem: não prova (passa na base)=5; prova (API ausente)=5; prova (asserção)=11; prova (exceção)=1
```

Os 5 que passam na base são de comportamento que o PR tem de manter. Nenhum teste do módulo cobre a parada durante o clone ou a worktree, por isso o A1 passou verde.
